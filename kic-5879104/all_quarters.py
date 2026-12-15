"""Reproduce the per-event, nine-quarter Kepler difference-image checks.

Examples
    python all_quarters.py --directory /path/to/mast-files --output results.csv
    python all_quarters.py --mast --output results.csv

Use the original archive files, without unpacking the compressed Kepler stamps.
The eclipse geometry is frozen from the first twelve events. Nothing here
attempts to discover a period. See images.md for the tests and their limits.
"""
import argparse
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path
from urllib.request import urlopen

from astropy.io import fits
from astropy.time import Time
from astropy.wcs import WCS
import numpy as np

import orbit
from location import locate, responses, sample
from photometry import SEED
from pixels import DATA, SOURCE, field, table

GIANT = "2053560826439325440"
LABELS = ("line", "pointing", "quadratic", "sides")
QUARTERS = (2, 3, 6, 8, 11, 12, 13, 15, 17)
CONTROL = {"forecast": 0., "before": -1.75, "after": 1.75, "quarter": 39.79435236216538/4}
GRIDS = {"inner": 0.1, "outer": 0.2}
LEVELS = (250, 750)


def coords(header, t, sky):
    """Mid-quarter sky positions in zero-based stamp coordinates."""
    w = WCS(naxis=2)
    for dest, name in [("ctype", "CTYP"), ("crpix", "CRPX"), ("crval", "CRVL"), ("cdelt", "CDLT")]:
        setattr(w.wcs, dest, [header[f"{i}{name}5"] for i in (1, 2)])
    w.wcs.pc = [[header[f"{i}{j}PC5"] for j in (1, 2)] for i in (1, 2)]
    yr = Time(2454833 + np.nanmedian(t), format="jd", scale="tdb").jyear
    delta = (yr - 2017.5) / 3.6e6
    positions = []
    for star in sky:
        ra, dec = float(star["ra"]), float(star["dec"])
        if star["pmra"] and star["pmdec"]:
            ra += delta * float(star["pmra"]) / np.cos(np.deg2rad(dec))
            dec += delta * float(star["pmdec"])
        positions.append((ra, dec))
    return np.asarray(w.all_world2pix(positions, 0))


def scene(q, directory, sky):
    files = table("pixel-files") + table("extra-pixels")
    target, = [r for r in files if int(r["quarter"]) == q and r["kind"] == "pixels"]
    ref, = [r for r in files if r["channel"] == target["channel"] and r["kind"] == "response"]
    url, size = target["url"], int(target["size_bytes"])
    if not url.startswith("https://archive.stsci.edu/missions/kepler/target_pixel_files/0058/005879114/"):
        raise ValueError("Unexpected field")
    if not 0 < size < 5_000_000:
        raise ValueError("Unexpected size")
    path = url.split("/")[-1]
    handle = urlopen(url, timeout=60) if directory is None else (directory / path).open("rb")
    with handle as stream:
        raw = stream.read(size + 1)
    if len(raw) != size or hashlib.sha256(raw).hexdigest() != target["sha256"]:
        raise ValueError(f"File mismatch in {path}")
    ids = [v["source_id"] for v in sky]
    if len(ids) != 73 or len(set(ids)) != len(ids):
        raise ValueError("Incomplete Gaia table")
    with fits.open(io.BytesIO(gzip.decompress(raw)), memmap=False) as hd:
        h, e, dat = hd[0].header, hd[1].header, hd[1].data
        if (h["QUARTER"], h["KEPLERID"], e["BJDREFI"], e["TIMESYS"]) != (q, 5879114, 2454833, "TDB"):
            raise ValueError("Unexpected object or time reference")
        for k in ("season", "module", "output", "channel"):
            if int(h[k.upper()]) != int(target[k]) or target[k] != ref[k]:
                raise ValueError(f"Detector mismatch in {path}")
        times = dat["TIME"].astype(float)
        stars = coords(e, times, sky)
        if q == int(ref["quarter"]):
            old = field(q)
            if max(np.linalg.norm(v - stars[ids.index(i)]) for i, v in old.items()) > 1.e-6:
                raise ValueError("Published coordinates did not reproduce")
        motion = np.c_[dat["POS_CORR1"], dat["POS_CORR2"]].astype(float)
        ok = (dat["QUALITY"] == 0) & np.isfinite(times) & np.isfinite(motion).all(axis=1)
        values = dat["FLUX"][ok].astype(float)
        size = hd[2].data.shape
        y, x = np.where((hd[2].data != 0) & np.isfinite(values).all(axis=0))
        origin = np.array([e["1CRV5P"], e["2CRV5P"]])
        if len(x) < 8:
            raise ValueError("Too few detector pixels")
    kernels = responses(int(ref["quarter"]), directory, origin + stars[ids.index(SOURCE)])
    return times[ok], motion[ok], values[:, y, x], np.c_[x, y], stars, ids, kernels, size


def profile(v, family, n, t):
    epoch = SEED["t0"] + n * SEED["p"] + family * SEED["gap"]
    obs = dict(fam=family, n=n, x=t-epoch, y=np.zeros_like(t), noise=1.)
    return orbit.predict(v, orbit.inputs([obs], 13), 84)


def loss_vector(mode, dt, m, p):
    """Linear weights mapping each pixel's time series to peak lost flux."""
    line = np.c_[np.ones_like(dt), dt]
    if mode == "sides":
        # Predict the trend from the two outer means alone.
        left = (dt < -.22).astype(float)
        right = (dt > .22).astype(float)
        left /= left.sum()
        right /= right.sum()
        mu = (p / p.sum()) @ dt
        right_frac = (mu - left @ dt) / ((right-left) @ dt)
        baseline = left * (1 - right_frac) + right * right_frac
        w = baseline - p / p.sum()
        w /= -(w @ p)
    else:
        design = line
        if mode == "pointing":
            design = np.c_[line, m - m.mean(axis=0)]
        if mode == "quadratic":
            design = np.c_[line, dt**2]
        residual = p - design @ np.linalg.lstsq(design, p, rcond=None)[0]
        w = -residual / (p @ residual)
    if not np.allclose(w @ np.c_[line, -p], [0, 0, 1], atol=1.e-8, rtol=0):
        raise ValueError("Invalid contrast weights")
    return w


def patterns(kernels, xy, stars, shift):
    """A common pointing offset for the whole field. Include nominal only once per grid."""
    tables = {}
    for label, size in GRIDS.items():
        for name, kernel in kernels.items():
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    delta = xy[None, :, :] - (stars + shift + np.array([i, j])*size)[:, None, :]
                    r = sample(kernel, delta[:, :, 0], delta[:, :, 1])
                    tables[(label, name, i, j)] = r
    return tables


def score(matrix, signal):
    """Separate fits to the same image. Fit a constant background at each trial."""
    col = matrix - matrix.mean(axis=1, keepdims=True)
    y = signal - np.mean(signal)
    den = np.sum(col**2, axis=1)
    eligible = (matrix.sum(axis=1) >= .05) & (den > 1.e-14)
    scale = np.zeros(len(den))
    scale[eligible] = np.maximum(0., (col[eligible] @ y) / den[eligible])
    r2 = scale**2 * den / max(y @ y, 1.e-20)
    r2[~eligible] = -1
    order = np.argsort(-r2, kind="stable")
    return order, scale, r2

def winner(ids, order, r2):
    if r2[order[0]] <= 0:
        return "none"
    if r2[order[0]] == r2[order[1]]:
        return "tie"
    return ids[order[0]]


def evaluate(scene_data, record, params, clock, tag, maps):
    t, motion, f, xy, stars, ids, kernels, size = scene_data
    target, giant = ids.index(SOURCE), ids.index(GIANT)
    q, n, label = int(record["Kepler_quarter"]), int(record["orbit"]), record["eclipse"]
    fam = "AB".index(label)
    c = clock["t0"] + n*clock["p"] + fam*clock["gap"]
    if abs(c + 2454833 - float(record["forecast_BJD_TDB"])) > 1.e-8:
        raise ValueError("Early event clock did not reproduce")
    off = CONTROL[tag]
    ix = abs(t - c - off) < 19 / 24
    dt = t[ix] - c - off
    grid = np.linspace(-.5, .5, 501)
    reference = profile(params, fam, n, c + grid)
    p = profile(params, fam, n, t[ix] - off) if np.any(ix) else np.array([])
    coverage = p.sum() * orbit.EXPOSURE / (reference.sum() * (grid[1] - grid[0]))
    valid = min(int(sum(dt < -.22)), int(sum(dt > .22))) >= 6 and coverage >= .60
    info = dict(quarter=q, orbit=n, eclipse=label, case=tag, bkjd=c + off, samples=len(dt),
                coverage=coverage, eligible=int(valid), pixels=len(xy))
    if not valid:
        yield info
        return
    peak = reference.max()
    p = p / peak
    m = motion[ix]
    grid_shift = np.average(m, axis=0, weights=p)
    prfs = patterns(kernels, xy, stars, grid_shift)
    nominal = prfs["inner", "triangle", 0, 0]
    frac = nominal.sum(axis=1)
    if min(frac[target], frac[giant]) < .05:
        raise ValueError("One of the two main sources is off the stamp")
    for mode in LABELS:
        w = loss_vector(mode, dt, m, p)
        loss = w @ f[ix]
        order, scale, r2 = score(nominal, loss)
        first = winner(ids, order, r2)
        alt = next(i for i in order if i != target)
        row = dict(**info, baseline=mode, predicted_peak_fraction=peak, sources=int(sum(r2 >= 0)),
                   target_on_stamp=frac[target], giant_on_stamp=frac[giant],
                   best=first, best_alternative=ids[alt], target_r2=r2[target],
                   alternative_r2=r2[alt], giant_r2=r2[giant], peak_loss_e_per_s=scale[target],
                   best_r2=r2[order[0]])
        for name in GRIDS:
            comparisons = [score(matrix, loss) for key, matrix in prfs.items() if key[0] == name]
            row[name + "_target_wins"] = sum(winner(ids, k, y) == SOURCE for k, _, y in comparisons)
            row[name + "_target_min_r2"] = min(y[target] for _, _, y in comparisons)
            row[name + "_target_min_gap"] = min(y[target] - np.delete(y, target).max()
                                                  for _, _, y in comparisons)
        if tag == "forecast":
            # Free position fit. The stellar coordinates enter only after fitting.
            pos, err = locate(xy - grid_shift, size, kernels["triangle"], loss, True)
            dist = np.linalg.norm(stars-pos, axis=1)
            accepted = 0
            for pixel in range(len(loss)):
                keep = np.arange(len(loss)) != pixel
                rank, _, fit = score(nominal[:, keep], loss[keep])
                accepted += int(winner(ids, rank, fit) == SOURCE)
            row.update(free_nearest=ids[int(np.argmin(dist))], free_r2=1-err**2,
                       distance_target=dist[target], distance_giant=dist[giant],
                       distance_alternative=np.delete(dist, target).min(), omit_wins=accepted)
            if mode == "line" and maps is not None:
                for (x, y), value, rs, rg in zip(xy, loss, nominal[target], nominal[giant]):
                    maps.append(dict(quarter=q, orbit=n, eclipse=label, column=x, row=y,
                                     lost_e_per_s=value, target_response=rs, giant_response=rg,
                                     width=size[1], height=size[0], fit_x=pos[0]+grid_shift[0],
                                     fit_y=pos[1]+grid_shift[1], target_x=stars[target, 0]+grid_shift[0],
                                     target_y=stars[target, 1]+grid_shift[1], giant_x=stars[giant, 0]+grid_shift[0],
                                     giant_y=stars[giant, 1]+grid_shift[1]))
        if tag != "forecast" and mode == "line":
            for star, source in (("target", target), ("giant", giant)):
                # At each exposure move the injected light with the measured pointing.
                dxy = xy[None, :, :] - (stars[source] + m)[:, None, :]
                r = sample(kernels["triangle"], dxy[:, :, 0], dxy[:, :, 1])
                for level in LEVELS:
                    altered = f[ix] - r * (level*p[:, None])
                    image = w @ altered
                    order2, _, r22 = score(nominal, image)
                    row[f"{star}_{level}_best"] = winner(ids, order2, r22)
                    row[f"{star}_{level}_r2"] = r22[source]
        yield row


def measure(directory, maps=None):
    sky, events = table("sky"), table("events")
    params = np.array(json.loads((DATA / "models.json").read_text(encoding="utf-8"))["early"]["parameters"])
    clock = orbit.clock(params)
    if len(events) != 24 or set(int(r["Kepler_quarter"]) for r in events) != set(QUARTERS):
        raise ValueError("Unexpected events")
    for q in QUARTERS:
        s = scene(q, directory, sky)
        for event in events:
            if int(event["Kepler_quarter"]) == q:
                for tag in CONTROL:
                    yield from evaluate(s, event, params, clock, tag, maps)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--mast", action="store_true")
    group.add_argument("--directory", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--maps", type=Path, help="Write the measured pixels for the 24 on-time line fits")
    args = parser.parse_args()
    maps = []
    rows = list(measure(args.directory, maps))
    for path, data in ((args.output, rows), (args.maps, maps)):
        if path is None:
            continue
        names = list(dict.fromkeys(key for row in data for key in row))
        with path.open("x", newline="", encoding="utf-8") as h:
            writer = csv.DictWriter(h, names, lineterminator="\n")
            writer.writeheader()
            writer.writerows(dict((k, f"{v:.10g}" if isinstance(v, (float, np.floating)) else v)
                                  for k, v in row.items()) for row in data)
    for mode in LABELS:
        for tag in ("forecast", "control"):
            chosen = [r for r in rows if r.get("baseline") == mode and (r["case"] == "forecast") == (tag == "forecast")]
            n = len(chosen)
            count = sum(r["best"] == SOURCE for r in chosen)
            strong = sum(r["best"] == SOURCE and r["target_r2"] >= .5 for r in chosen)
            robust = sum(r["inner_target_wins"] == 27 for r in chosen)
            print(mode, tag, n, "target", count, "substantial", strong, "all 27", robust)
    on = [r for r in rows if r["case"] == "forecast" and r.get("baseline") == "line"]
    print("Free locations nearest target", sum(r["free_nearest"] == SOURCE for r in on), "of", len(on))
    print("Pixel omission", sum(r["omit_wins"] for r in on), "of", sum(r["pixels"] for r in on))
    tests = [r for r in rows if "target_250_best" in r]
    for name, source in (("target", SOURCE), ("giant", GIANT)):
        for level in LEVELS:
            count = sum(r[f"{name}_{level}_best"] == source for r in tests)
            print("artificial", name, level, count, "of", len(tests))


if __name__ == "__main__":
    main()
