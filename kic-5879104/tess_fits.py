"""Optional full verification with the source FITS files (NumPy and Astropy).

Use --directory DIR with s40.fits or s40.zip etc and two original Kepler
light curves. Alternatively, --mast requests the inputs from MAST in memory.
This script never changes the catalog, timestamps, or reference amplitudes.
"""
import argparse
import csv
import hashlib
import io
import warnings
import zipfile
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS

from tess import (DATA, E, P, GAP, SECTORS, centers, check, close, column, coverage, fit,
                  group, physical_profile, rows, shoulders, timing, trapezoid)
from tess_response import INFO, images


def source(directory, name, url):
    if directory is not None:
        path = directory / name
        if not path.exists() and name.startswith("s"):
            path = path.with_suffix(".zip")
        return path.read_bytes()
    parts = urlsplit(url)
    check(parts.scheme == "https" and parts.netloc in ("mast.stsci.edu", "archive.stsci.edu"), "Archive URL")
    with urlopen(url, timeout=160) as stream:
        raw = stream.read(12000001)
    check(len(raw) < 12000001, f"Unexpected size for {name}")
    return raw


def unpack(raw):
    if raw[:2] != b"PK":
        return raw
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        entry, = [p for p in archive.infolist() if p.filename.endswith(".fits")]
        check(entry.file_size <= 45000000, "Unexpected FITS size")
        return archive.read(entry)


def exposure_times(t, corr):
    """Correct the reference direction using the projected Horizons ephemeris."""
    dates = rows("delay")
    grid = column(dates, "JD_TDB")
    y = column(dates, "delay_s")
    rate = column(dates, "delay_rate_s_per_s")
    jd = t + 2454833.0 - corr
    right = np.searchsorted(grid, jd, side="right")
    check(min(right) >= 1 and max(right) < len(grid), "Spacecraft ephemeris coverage")
    left = right - 1
    step = grid[right] - grid[left]
    check(max(step) <= 0.376, "Interpolation gap")
    u = (jd - grid[left]) / step
    delay = ((1 + 2*u)*(1-u)**2 * y[left] + u**2*(3-2*u) * y[right] +
             step*86400*(u*(1-u)**2 * rate[left] + (u-1)*u**2 * rate[right]))
    return delay - 86400 * corr


def extract(data, m):
    raw = unpack(data)
    if hashlib.sha256(raw).hexdigest() != m["sha"]:
        # A new cutout can differ in e.g. header creation time.
        print(f"Sector {m['sector']} has a different file hash. Testing the numerical values.")
    with fits.open(io.BytesIO(raw), memmap=False) as hd:
        main, hdr, a = hd[0].header, hd[1].header, hd[1].data
        check((main["SECTOR"], main["CAMERA"], main["CCD"]) == (m["sector"], m["cam"], m["ccd"]),
              "Wrong detector")
        check(hdr["TIMESYS"] == "TDB" and hdr["BJDREFI"] == 2457000 and hdr["TIMEPIXR"] == 0.5,
              "Clock metadata")
        check(hdr["TTYPE5"] == "FLUX" and a["FLUX"].shape[1:] == (5, 5), "Image size")
        x0, y0 = hdr["1CRV5P"], hdr["2CRV5P"]
        check(m["columns"] == [x0, x0+4] and m["rows"] == [y0, y0+4], "Cutout coordinates")
        if not (45 <= x0 <= 2088 and 1 <= y0 <= 2044):
            check(not m["fully"] and m["sector"] == 14, "Unexpected edge")
            return None
        close(hdr["TIMEDEL"], m["cadence"], "Exposure spacing", 1e-10)
        t = a["TIME"].astype(float) + 2167.0
        flux = a["FLUX"].astype(float)
        mask = (a["QUALITY"] == 0) & np.isfinite(t) & np.isfinite(flux).all(axis=(1, 2))
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            wcs = WCS(hd[2].header, naxis=2)
        xy = np.asarray(wcs.all_world2pix(m["ra"], m["dec"], 0))
        close(xy, m["xy"], "Reference position", 2e-6)
        corr = a["TIMECORR"][mask].astype(float)
        t, flux = t[mask], flux[mask]
    check(len(t) == m["n"] and np.all(np.diff(t) > 0), "Cadences")
    close([t[0], t[-1]], [m["start"], m["stop"]], "Time interval", 2e-9)
    yy, xx = np.indices((5, 5))
    radius = np.hypot(xx - xy[0], yy - xy[1])
    edge = (xx == 0) | (xx == 4) | (yy == 0) | (yy == 4)
    outer = edge & (radius > 1.8)
    median = np.median(flux, axis=0)
    pool = outer & (median <= np.median(median[outer]))
    check(np.argwhere(pool).tolist() == m["bg"], "Sky pixels")
    ap = radius <= 1.25
    raw = flux[:, ap].sum(axis=1)
    sky = np.median(flux[:, pool], axis=1)
    edge_light = raw - ap.sum() * np.median(flux[:, edge], axis=1)
    small, large = [np.sum(flux[:, radius <= r] - sky[:, None], axis=1) for r in (0.85, 1.8)]
    values = np.column_stack((raw, ap.sum() * sky, small, large, edge_light))
    return t, corr, flux.reshape(len(t), 25), values


def control_times(t, h, cadence):
    for center in np.arange(t[0] + 0.72, t[-1] - 0.71, 0.45):
        if min(abs((center - e + P/2) % P - P/2) for e in (E, E + GAP)) < 0.74:
            continue
        x = t[abs(t - center) < 0.72] - center
        if coverage(x, trapezoid(x, h, cadence), h, cadence)[0]:
            yield center


def compare(m, arrays, event, light, controls):
    t, corr, pixels, values = arrays
    h, cadence = event["kind"], m["cadence"]
    c, = [x for n, x in centers(t[0], t[-1], h) if n == int(event["cycle"])]
    nearby = abs(t - c) < 0.77
    close(t[nearby] - c, column(light, "dt_d"), "Relative times", 2e-9)
    close(exposure_times(t[nearby], corr[nearby]), column(light, "correction_s"), "Direction changes")
    for i, key in enumerate(("raw", "sky", "r085", "r180", "edge125")):
        close(values[nearby, i], column(light, key), key)
    shifted = list(control_times(t, h, cadence))
    close(np.array(shifted) - 2167, column(controls, "BTJD"), "Shifted windows", 2e-9)
    profile = physical_profile(h, cadence)
    net = values[:, 0] - values[:, 1]
    for row, moment in zip([event] + controls, [c] + shifted):
        mask = abs(t - moment) < 0.72
        x = t[mask] - moment
        model = trapezoid(x, h, cadence)
        close(fit(x, pixels[mask], model), images([row])[0], "Difference image")
        loss = fit(x, net[mask], model)
        close(loss, float(row["loss125" if row is event else "loss"]), "Aperture amplitude")
        if row is event:
            continue
        edge = shoulders(x, values[mask, 4])
        if row["edge"]:
            close(edge, float(row["edge"]), "Shifted perimeter estimate")
        else:
            check(edge is None, "Unexpected coverage")
        _, shift = timing(x, net[mask], profile, float(event["orbit_loss"]))
        expected = int(row["injected_offset_min"]) if row["injected_offset_min"] else None
        check(shift == expected, "Timing injection")


def verify_tess(directory):
    events, light, controls = rows("events"), rows("light"), rows("controls")
    for s, m in SECTORS.items():
        a = extract(source(directory, f"s{s}.fits", m["url"]), m)
        if a is None:
            print(f"Sector {s} excluded at the detector edge.")
            continue
        t, _, pixels, _ = a
        group_events = [r for r in events if r["sector"] == s]
        if group_events:
            outside = np.ones(len(t), dtype=bool)
            for center in (E, E + GAP):
                outside &= abs((t - center + P/2) % P - P/2) > 0.75
            consecutive = outside[1:] & outside[:-1] & (np.diff(t) < 1.15 * m["cadence"])
            noise = np.median(abs(np.diff(pixels, axis=0)[consecutive]), axis=0)
            close(noise, INFO["fields"][s]["noise"], "Pixel scatter")
        for event in group_events:
            compare(m, a, event, group(light, event), group(controls, event))
        print(f"Sector {s} verified, {len(group_events)} events.")


def verify_rotator(directory):
    with (DATA / "rotation-windows.csv").open(encoding="utf-8") as stream:
        windows = list(csv.DictReader(stream))
    for quarter in (2, 14):
        entries = [x for x in windows if int(x["quarter"]) == quarter]
        url = entries[0]["url"]
        raw = source(directory, url.split("/")[-1], url)
        check(hashlib.sha256(raw).hexdigest() == entries[0]["sha256"], "Kepler file hash")
        with fits.open(io.BytesIO(raw), memmap=False) as hd:
            check(hd[0].header["KEPLERID"] == 5962714 and hd[0].header["QUARTER"] == quarter, "Kepler ID")
            data = hd["LIGHTCURVE"].data
            t = data["TIME"].astype(float)
            y = np.column_stack([data[k].astype(float) for k in ("PDCSAP_FLUX", "SAP_FLUX")])
            good = (data["SAP_QUALITY"] == 0) & np.isfinite(t) & np.all((y > 0) & np.isfinite(y), axis=1)
            t, y = t[good], y[good]
        for r in entries:
            kind = r["kind"]
            center = E + (GAP if kind == "B" else 0) + P * int(r["cycle"])
            close(center, float(r["BKJD"]), "Kepler clock", 2e-9)
            use = abs(t - center) < 0.72
            x = t[use] - center
            m = trapezoid(x, kind, 0.02043365)
            width = 0.23816118173936268 if kind == "A" else 0.27380101042717425
            counts = [(x < -width).sum(), (m > 0).sum(), (x > width).sum()]
            check(counts == [int(r[k]) for k in ("left", "overlap", "right")], "Kepler sampling")
            if min(counts) < 5 or coverage(x, m, kind, 0.02043365)[1] < 0.70:
                check(not r["pdc_ppm"] and not r["sap_ppm"], "Missing data")
                continue
            design = np.column_stack((np.ones(len(x)), x, -m))
            z = np.linalg.lstsq(design, y[use], rcond=None)[0]
            close(1.e6*z[2]/z[0], [float(r["pdc_ppm"]), float(r["sap_ppm"])], "KIC 5962714", 0.001)
    print("Both Kepler quarters of KIC 5962714 verified.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    choices = parser.add_mutually_exclusive_group(required=True)
    choices.add_argument("--directory", type=Path)
    choices.add_argument("--mast", action="store_true")
    args = parser.parse_args()
    verify_tess(args.directory)
    verify_rotator(args.directory)
