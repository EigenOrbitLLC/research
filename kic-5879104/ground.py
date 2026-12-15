"""Test the Kepler clock on later Zwicky Transient Facility measurements.

All calibration, source selection and time conversion precede this test.
See methods.md for the IRSA identifiers and reduction of the input table.
"""
import csv
from pathlib import Path
import numpy as np

from eclipse import EPOCH, INTERVAL, PERIOD, SHAPE, eclipse

DATA = Path(__file__).resolve().parent / "data" / "ztf.csv"


def profiles(t, shift):
    curves = []
    for name, gap in (("primary", 0.), ("secondary", INTERVAL)):
        dt = (t - (EPOCH + gap + shift) + PERIOD/2) % PERIOD - PERIOD/2
        curves.append(eclipse(dt, *SHAPE[name], exposure=30./86400))
    return np.array(curves)


def score(a, y):
    numerator = a @ y
    denominator = np.sum(a*a, axis=1)
    return float(np.sum(np.maximum(0, numerator)**2 / np.maximum(1.e-7, denominator)))


def fit(a, y, night):
    covered = a > 0.015
    nights = np.unique(night[covered])
    if not len(nights):
        return 0, 0, np.nan, np.nan, np.nan
    depth = (a @ y) / (a @ a)
    omitted = []
    for k in nights:
        mask = night != k
        denom = a[mask] @ a[mask]
        if denom > 1.e-7:
            omitted.append(float(a[mask] @ y[mask] / denom))
    return (int(sum(covered)), len(nights), float(depth),
            min(omitted, default=np.nan), max(omitted, default=np.nan))


def compare(t, y):
    base = score(profiles(t, 0.), y)
    shifted = []
    width = max(x[0] for x in SHAPE.values())
    for j in range(1, 1001):
        s = PERIOD * j / 1001
        if min(s, PERIOD - s) < width:
            continue
        a = profiles(t, s)
        if min((a > 0.015).sum(axis=1)) < 1:
            continue
        shifted.append(score(a, y))
    return sum(v >= base for v in shifted), len(shifted)


def check(kic):
    with DATA.open(newline="", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if int(r["kic"]) == kic]
    t = np.array([float(r["bkjd_tdb"]) for r in rows])
    night = np.array([int(r["night_utc_mjd"]) for r in rows])
    band = np.array([r["band"] for r in rows])
    loss = 1 - np.array([float(r["relative_flux"]) for r in rows])
    print(f"KIC {kic}, {len(rows)} exposures on {len(np.unique(night))} UTC dates")
    if len(set((r["expid"], r["band"]) for r in rows)) != len(rows):
        raise ValueError("Duplicate exposures")
    totals = []
    for b in ("gr", "g", "r"):
        sel = np.isin(band, list(b))
        for name, a in zip(("primary", "secondary"), profiles(t[sel], 0.)):
            n, dates, depth, lo, hi = fit(a, loss[sel], night[sel])
            print(f"  {b:2s} {name:9s} {n:2d} samples / {dates} nights   "
                  f"depth {depth:.3%}, omit-one-night range {lo:.3%} to {hi:.3%}")
            if b == "gr":
                totals.append(depth)
    better, tested = compare(t, loss)
    print(f"  Equal or higher two-eclipse score at {better}/{tested} alternative shifts")
    reference = {5879104: (1933, 789, .2160234, .09116, 0, 986),
                 5879114: (1819, 761, -.00008957, .00083, 658, 981)}[kic]
    if not np.allclose([len(rows), len(np.unique(night)), *totals, better, tested],
                       reference, atol=1.e-5, rtol=0):
        raise ValueError("Ground test failed to reproduce reference numbers")
    return totals, better, tested


if __name__ == "__main__":
    for star in (5879104, 5879114):
        check(star)
