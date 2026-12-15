"""Recover repeated dips from Kepler target pixels using no orbital input.

Use "python pixels.py --mast" (NumPy, Astropy) or supply the four target
pixel files in a directory. This is a second extraction from Kepler, not
a second observatory. The source coordinates and chosen quarters are known.
"""
import argparse
import csv
import gzip
import hashlib
import io
from pathlib import Path
from urllib.request import urlopen

import numpy as np
from astropy.io import fits

DATA = Path(__file__).resolve().parent / "data"
SOURCE = "2053560723360107264"
QUARTERS = (2, 11, 12, 13)


def table(name):
    with (DATA / (name + ".csv")).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def inputs():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--mast", action="store_true", help="Read the original files directly from MAST")
    group.add_argument("--directory", type=Path, help="Path containing files with the original filenames")
    return parser.parse_args().directory


def read_file(q, kind, directory):
    row, = [a for a in table("pixel-files") if int(a["quarter"]) == q and a["kind"] == kind]
    url = row["url"]
    if not url.startswith("https://archive.stsci.edu/missions/kepler/"):
        raise ValueError("Unrecognized archive")
    size = int(row["size_bytes"])
    if not 0 < size < 10_000_000:
        raise ValueError("Unexpected file size")
    name = url.split("/")[-1]
    stream = urlopen(url, timeout=60) if directory is None else (directory / name).open("rb")
    with stream as fh:
        b = fh.read(size + 1)
    if len(b) != size or hashlib.sha256(b).hexdigest() != row["sha256"]:
        raise ValueError(f"File changed or incomplete: {name}")
    return b


def field(q):
    return {r["gaia_source_id"]: np.array([float(r["column"]), float(r["row"])])
            for r in table("field") if int(r["quarter"]) == q}


def stamp(q, directory):
    raw = gzip.decompress(read_file(q, "pixels", directory))
    with fits.open(io.BytesIO(raw), memmap=False) as hd:
        h, e, a = hd[0].header, hd[1].header, hd[1].data
        if (h["QUARTER"], h["KEPLERID"], e["BJDREFI"], e["TIMESYS"]) != (q, 5879114, 2454833, "TDB"):
            raise ValueError("Unexpected star, quarter or time system")
        t = a["TIME"].astype(float)
        motion = np.array([a["POS_CORR1"], a["POS_CORR2"]], dtype=float).T
        ok = (a["QUALITY"] == 0) & np.isfinite(t) & np.isfinite(motion).all(axis=1)
        f = a["FLUX"][ok].astype(float)
        y, x = np.where(np.isfinite(f).all(axis=0) & (hd[2].data != 0))
        origin = np.array([e["1CRV5P"], e["2CRV5P"]])
        return t[ok], f[:, y, x], np.c_[x, y], motion[ok], origin, hd[2].data.shape


def extract(q, directory, width=49, count=1):
    """Use only sky distance to pick the nearest collected pixel(s)."""
    time, flux, xy, _, _, _ = stamp(q, directory)
    columns = np.argsort(np.linalg.norm(xy - field(q)[SOURCE], axis=1))[:count]
    f = flux[:, columns].sum(axis=1)
    # Require a full local median window in a contiguous segment.
    halflen = width // 2
    chunks = []
    for ix in np.split(np.arange(len(time)), np.flatnonzero(np.diff(time) > 0.061) + 1):
        if len(ix) < width:
            continue
        med = np.median(np.lib.stride_tricks.sliding_window_view(f[ix], width), axis=1)
        j = ix[halflen:-halflen]
        chunks.append(np.c_[time[j], med - f[j]])
    t, loss = np.vstack(chunks).T
    loss -= np.median(loss)
    return t, loss / (1.4826 * np.median(abs(loss)))


def events(t, z, threshold=5.0):
    """Group large losses. No period, phase or list of eclipses is supplied."""
    out = []
    high = np.flatnonzero(z >= threshold)
    for j in np.split(high, np.flatnonzero(np.diff(t[high]) > 0.065) + 1):
        if len(j) < 3 or t[j[-1]] - t[j[0]] > 0.50:
            continue
        out.append([float(np.average(t[j], weights=z[j])), float(np.max(z[j])), len(j)])
    return out


def trains(t, centers, tol=0.075, minimum=2., maximum=120.):
    """Enumerate possible cycle counts between pairs of dips.

    Windows with at least 3 retained exposures can count as missed. A hit
    gains one point and a covered miss loses one. Keep the lowest timing
    residual if two trains have the same score and number of hits.
    """
    centers = np.asarray(centers)
    seen = set()
    result = []
    for i, epoch in enumerate(centers):
        for end in centers[i+1:]:
            gap = end - epoch
            k = np.arange(max(1, int(np.ceil(gap / maximum))), int(gap / minimum) + 1)
            periods = gap / k
            phase = centers[None, :] - epoch
            cycles = np.rint(phase / periods[:, None])
            aligned = abs(phase - cycles * periods[:, None]) <= tol
            for j in np.flatnonzero(aligned.sum(axis=1) >= 3):
                ids = np.flatnonzero(aligned[j])
                n = cycles[j, ids].astype(int)
                n -= n[0]
                key = (tuple(ids), tuple(n))
                if key in seen or min(np.diff(n)) <= 0:
                    continue
                seen.add(key)
                period, zero = np.polyfit(n, centers[ids], 1)
                rms = np.mean((centers[ids] - zero - n * period)**2)**.5
                a = int(np.floor((t[0] - zero) / period))
                b = int(np.ceil((t[-1] - zero) / period))
                omitted = zero + period * np.setdiff1d(np.arange(a, b + 1), n)
                counts = np.searchsorted(t, omitted + tol) - np.searchsorted(t, omitted - tol)
                missed = int((counts >= 3).sum())
                result.append((len(ids) - missed, len(ids), -float(rms), float(period),
                               float(zero), list(map(int, ids)), missed))
    return sorted(result, reverse=True)


def measure(directory, width=49, count=1, threshold=5., invert=False):
    visible, features = [], []
    for q in QUARTERS:
        t, z = extract(q, directory, width, count)
        visible.extend(t)
        for e, strength, length in events(t, -z if invert else z, threshold):
            features.append((e, strength, length, q))
    t = np.sort(visible)
    centers = np.array([a[0] for a in features])
    first = trains(t, centers)
    if not first:
        return features, [], []
    free = np.delete(centers, first[0][5])
    second = trains(t, free)
    return features, first, second


def main():
    dips, first, second = measure(inputs())
    print("Dip centers in BKJD, peak in robust scatter units, samples, quarter")
    for x, z, n, q in dips:
        print(f"{x:12.5f} {z:9.2f} {n:4}  Q{q}")
    for label, peaks in [("First", first), ("After removing first", second)]:
        if not peaks:
            print(label, "no train with at least three events")
            continue
        _, hits, _, p, e, _, missing = peaks[0]
        print(f"{label}: {p:.6f} d, first center {e:.5f}, {hits} dips, {missing} covered misses")
    if first and second:
        print(f"Gap modulo the first period: {(second[0][4] - first[0][4]) % first[0][3]:.5f} d")


if __name__ == "__main__":
    main()
