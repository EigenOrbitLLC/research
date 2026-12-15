"""Could the deeper eclipse simply repeat four times as often?

The Villanova EB and Kepler DR25 tables contain a loose timing match to
one phase of KIC 5879104. Test every intervening opportunity in both
instruments. This is an identity check with a fixed clock, not a blind search.
"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
import photometry
from eclipse import SHAPE

DATA = Path(__file__).resolve().parent / "data"
OTHER_PERIOD = 9.9487462
OTHER_BKJD = 54966.802029 - 54833.0  # KIC 5286786 in the Villanova EB table


def clocks():
    m = json.loads((DATA / "models.json").read_text(encoding="utf-8"))["full"]["clock_bkjd"]
    period, epoch, offset = m["p"], m["t0"], m["gap"]
    width = SHAPE["primary"][0]
    yield "A", period, epoch, width
    yield "B", period, epoch + offset, SHAPE["secondary"][0]
    for j in range(1, 4):
        yield f"A+{j}/4", period, epoch + j * period / 4.0, width
    # Place the catalog clock on the same four phases, retaining its
    # original offset and period. No shift to match the observed eclipses.
    k = round((epoch - OTHER_BKJD) / OTHER_PERIOD)
    for j in range(4):
        yield f"EB{j}", 4 * OTHER_PERIOD, OTHER_BKJD + (k+j) * OTHER_PERIOD, width


def phase(t, p, e):
    return (t - e + p/2) % p - p/2


def space_rows(data, key, p, e, w):
    t = data["TIME"].astype(float)
    flux = data["FLUX"].astype(float)
    out = []
    centers = e + p * np.arange(np.ceil((t.min()-e)/p), np.floor((t.max()-e)/p) + 1)
    for center in centers:
        d = (t - center) / w
        inside = np.abs(d) <= 0.25
        before = (d > -2) & (d < -0.75)
        after = (d > 0.75) & (d < 2)
        if inside.sum() < 3 or min(before.sum(), after.sum()) < 2:
            continue
        observed = inside | before | after
        quarters = np.unique(data["QUARTER"][observed])
        if len(quarters) != 1:
            continue
        baseline = (np.median(flux[before]) + np.median(flux[after])) / 2
        fraction = 1 - np.mean(flux[inside]) / baseline
        out.append((key, "Kepler", int(quarters[0]), float(center), int(inside.sum()), float(fraction)))
    return out


def ground_rows(key, p, e, w):
    with (DATA / "ztf.csv").open(encoding="utf-8", newline="") as handle:
        rows = [r for r in csv.DictReader(handle) if int(r["kic"]) == 5879104]
    t = np.array([float(r["bkjd_tdb"]) for r in rows])
    night = np.array([int(r["night_utc_mjd"]) for r in rows])
    loss = 1 - np.array([float(r["relative_flux"]) for r in rows])
    inside = np.abs(phase(t, p, e)) <= 0.25 * w
    out = []
    for day in np.unique(night[inside]):
        same = inside & (night == day)
        out.append((key, "ZTF", int(day), float(t[same].mean()), int(same.sum()), float(loss[same].mean())))
    return out


def records(data):
    selected = photometry.select(data)
    out = []
    for key, p, e, w in clocks():
        out.extend(space_rows(selected, key, p, e, w))
        out.extend(ground_rows(key, p, e, w))
    return out


def summarize(rows):
    for name in ("Kepler", "ZTF"):
        for key, *_ in clocks():
            subset = [r for r in rows if r[0] == key and r[1] == name]
            if not subset:
                print(name, key, "no coverage")
                continue
            y = np.array([a[-1] for a in subset])
            print(f"{name:6s} {key:6s} n={len(y):2d}  points={sum(a[-2] for a in subset):3d}"
                  f"  median loss {np.median(y):8.4%}  span [{min(y):.3%}, {max(y):.3%}]")


def figure(rows):
    """One point for each valid Kepler window. Horizontal spread separates cycles."""
    series = [
        ("A", "Deep eclipse", "#07665e"), ("B", "Shallow eclipse", "#07665e"),
        ("A+1/4", "One quarter", "#8b4419"), ("A+2/4", "One half", "#8b4419"),
        ("A+3/4", "Three quarters", "#8b4419"),
    ]
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 452" width="960" height="452" role="img" aria-labelledby="title desc">',
        '<title id="title">Does KIC 5879104 dim every 9.95 days?</title>',
        '<desc id="desc">The two known eclipses lose a median 18.36% and 9.47% of the light. '
        'All 46 intervening windows are within 0.23% of zero.</desc>',
        '<rect width="960" height="452" fill="#fbfcfa"/>',
        '<g font-family="Arial, Helvetica, sans-serif">',
    ]

    def text(x, y, title, size, color="#192f3c", align="middle", weight="400"):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                   f'font-weight="{weight}" text-anchor="{align}">{title}</text>')

    def line(x, y, x1, y1, color, stroke=1):
        out.append(f'<path d="M{x} {y}L{x1} {y1}" stroke="{color}" stroke-width="{stroke}"/>')

    text(30, 40, "Does KIC 5879104 dim every 9.95 days?", 27, align="start", weight="bold")
    text(30, 69, "Each dot is one Kepler window. The bars show the median loss of light.", 18, "#4d6470", "start")
    text(247, 114, "Observed eclipses", 18, "#07665e", weight="bold")
    text(666, 114, "Extra eclipses a shorter cycle would require", 18, "#8b4419", weight="bold")
    line(418, 97, 418, 416, "#bcc9c7")
    for tick in range(0, 21, 5):
        y = 350 - 9.6 * tick
        text(63, y + 5, str(tick) + "%", 15, "#435b66", "end")
        line(77, y, 929, y, "#bdcacc" if tick == 0 else "#dce4e3")
    for (key, label, color), x in zip(series, [163, 331, 500, 666, 832]):
        values = [100 * v[-1] for v in rows if v[:2] == (key, "Kepler")]
        median = np.median(values)
        for pos, v in zip(np.linspace(-51, 51, len(values)), values):
            out.append(f'<circle cx="{x+pos:.1f}" cy="{350-9.6*v:.2f}" r="3" fill="{color}"/>')
        ym = round(350 - 9.6 * median, 2)
        line(x-56, ym, x+56, ym, color, 1.5)
        text(x, round(350 - 9.6 * max(values) - 13), f"{median:.3f}%" if key.startswith("A+") else f"{median:.2f}%",
             17, color, weight="bold")
        text(x, 384, label, 17)
        text(x, 408, f"{len(values)} windows", 16, "#4d6470")
    text(30, 437, "Fractions refer to the 39.794-day period after the deep eclipse. Negative loss means a slight brightening.",
         15, "#4d6470", "start")
    out.extend(["</g>", "</svg>"])
    return "\n".join(out) + "\n"


def bundled():
    with (DATA / "quarter-phases.csv").open(encoding="utf-8", newline="") as f:
        return [(v["phase"], v["survey"], int(v["quarter_or_night"]), float(v["time_bkjd"]),
                 int(v["points"]), float(v["fractional_loss"])) for v in csv.DictReader(f)]


def verify(saved, actual):
    if len(saved) != len(actual):
        raise ValueError("Observation counts differ")
    for u, v in zip(saved, actual):
        if u[:3] != v[:3] or u[4] != v[4] or not np.allclose([u[3], u[5]], [v[3], v[5]], rtol=0, atol=1.e-8):
            raise ValueError("Phase measurements differ")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--fits", type=Path, help="Local KIC 5879104 KBonus FITS file")
    group.add_argument("--mast", action="store_true", help="Fetch the pinned KBonus table")
    parser.add_argument("--figure", type=Path, help="Save the Kepler comparison as SVG")
    args = parser.parse_args()
    saved = bundled()
    ground = [r for r in saved if r[1] == "ZTF"]
    verify(ground, [r for k, p, e, w in clocks() for r in ground_rows(k, p, e, w)])
    if args.fits or args.mast:
        verify(saved, records(photometry.load(args.fits)))
    summarize(saved)
    if args.figure:
        args.figure.write_text(figure(saved), encoding="utf-8", newline="\n")
