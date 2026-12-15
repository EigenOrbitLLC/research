"""Project each freely fitted position into the other Kepler quarters.

Takes the same --mast or --directory options as all_quarters.py. Reads the
measured line-fit images in data/image-pixels.csv. Uses no footprint threshold.
"""
import argparse
import csv
import gzip
import hashlib
import io
from urllib.request import urlopen

import numpy as np
from astropy.coordinates import SkyCoord
from astropy.io import fits
from astropy.wcs import WCS

from all_quarters import QUARTERS, SOURCE, coords, responses, sample, table


def calibration(q, directory):
    files = table("pixel-files") + table("extra-pixels")
    stamp, = [r for r in files if int(r["quarter"]) == q and r["kind"] == "pixels"]
    ref, = [r for r in files if r["channel"] == stamp["channel"] and r["kind"] == "response"]
    url = stamp["url"]
    if not url.startswith("https://archive.stsci.edu/missions/kepler/target_pixel_files/0058/005879114/"):
        raise ValueError("Unexpected stamp location")
    name = url.split("/")[-1]
    stream = urlopen(url, timeout=60) if directory is None else (directory / name).open("rb")
    with stream as h:
        b = h.read(5_000_001)
    if len(b) != int(stamp["size_bytes"]) or hashlib.sha256(b).hexdigest() != stamp["sha256"]:
        raise ValueError("Changed image file")
    with fits.open(io.BytesIO(gzip.decompress(b)), memmap=False) as hd:
        if hd[0].header["QUARTER"] != q or hd[0].header["KEPLERID"] != 5879114:
            raise ValueError("Mismatch")
        e = hd[1].header
        # The aperture image has its own WCS for the same pixel array.
        wcs = WCS(hd[2].header, naxis=2)
        star, = [s for s in table("sky") if s["source_id"] == SOURCE]
        target = coords(e, hd[1].data["TIME"], [star])[0]
        origin = np.array([e["1CRV5P"], e["2CRV5P"]])
        # Check pixel scale and the reference location against the star position.
        if not 3.8 < np.sqrt(abs(np.linalg.det(wcs.pixel_scale_matrix)))*3600 < 4.1:
            raise ValueError("Unrecognized Kepler pixel scale")
        center = wcs.pixel_to_world(*target)
        catalog = SkyCoord(float(star["ra"]), float(star["dec"]), unit="deg")
        if center.separation(catalog).arcsec > 1.0:
            raise ValueError("Coordinate frames disagree")
    kernels = responses(int(ref["quarter"]), directory, origin + target)
    return wcs, center, target, kernels["triangle"]


def position(info, key):
    return np.array([float(info[key + "_" + a]) for a in "xy"])


def solve(xy, data, loc, prf):
    dx, dy = (xy - loc).T
    response = sample(prf, dx, dy)
    x = np.c_[np.ones(len(data)), response]
    beta = np.linalg.lstsq(x, data, rcond=None)[0]
    scale = max(0., beta[1])
    signal = data - scale*response
    residual = signal - signal.mean()
    power = max(0., 1. - residual @ residual / np.sum((data-data.mean())**2))
    return float(response.sum()), float(scale), float(power)


def run(directory):
    calib = {q: calibration(q, directory) for q in QUARTERS}
    signals = {}
    for r in table("image-pixels"):
        event = (int(r["quarter"]), int(r["orbit"]), r["eclipse"])
        signals.setdefault(event, []).append(r)
    if len(signals) != 24:
        raise ValueError("Expected 24 images")
    proposals = {}
    for event, pixels in signals.items():
        wcs, center, origin, _ = calib[event[0]]
        r = pixels[0]
        loc = origin + position(r, "fit") - position(r, "target")
        sky = wcs.pixel_to_world(*loc)
        proposals[event] = (center.position_angle(sky), center.separation(sky))
    for event, pixels in signals.items():
        q, n, family = event
        wcs, center, origin, prf = calib[q]
        xy = np.array([[int(v["column"]), int(v["row"])] for v in pixels])
        data = np.array([float(v["lost_e_per_s"]) for v in pixels])
        r = pixels[0]
        host = position(r, "target")
        frac, scale, r2 = solve(xy, data, host, prf)
        giant = solve(xy, data, position(r, "giant"), prf)
        for other, (pa, dist) in proposals.items():
            there = center.directional_offset_by(pa, dist)
            loc = host + np.asarray(wcs.world_to_pixel(there)) - origin
            if event == other and np.linalg.norm(loc - position(r, "fit")) > 1.e-6:
                raise ValueError("Failed to reconstruct fitted coordinates")
            area, flux, score = solve(xy, data, loc, prf)
            yield dict(quarter=q, orbit=n, eclipse=family, source_quarter=other[0], source_orbit=other[1],
                       source_eclipse=other[2], self_fit=int(other == event), offset_arcsec=dist.arcsec,
                       pa_east_of_north=pa.deg, x=loc[0], y=loc[1], target_fraction=frac,
                       target_loss=scale, target_r2=r2, giant_r2=giant[2], projected_fraction=area,
                       projected_loss=flux, projected_r2=score)


def main():
    from pathlib import Path
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--mast", action="store_true")
    group.add_argument("--directory", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    rows = list(run(args.directory))
    if args.output:
        with args.output.open("x", encoding="utf-8", newline="") as h:
            writer = csv.DictWriter(h, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows({k: f"{v:.10g}" if isinstance(v, (float, np.floating)) else v
                              for k, v in row.items()} for row in rows)
    outside = [r for r in rows if (r["source_quarter"], r["source_orbit"], r["source_eclipse"]) == (6, 10, "A")]
    example, = [r for r in outside if r["self_fit"]]
    print("Q6 10A", example)
    rest = [r for r in outside if not r["self_fit"]]
    print("Target wins against this position in other events",
          sum(r["target_r2"] > r["projected_r2"] for r in rest), "of", len(rest))
    print("Projected fit range in other events", min(r["projected_r2"] for r in rest),
          max(r["projected_r2"] for r in rest))


if __name__ == "__main__":
    main()
