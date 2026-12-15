"""Make a static figure from the measurements, fit and timing table."""

from html import escape
from pathlib import Path

import numpy as np

import orbit
from reproduce import DATA, read_rows
import json

INK = "#f5f8fc"
MID = "#b6c7dc"
DIM = "#90a8c4"
RULE = "#30445f"
A = "#62d9e9"
B = "#ffb786"
BODY = "Arial, Helvetica, sans-serif"
MONO = "Consolas, 'Liberation Mono', monospace"
svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 1170" width="1600" height="1170" role="img" aria-labelledby="title desc">',
    '<title id="title">KIC 5879104, an eccentric eclipsing binary candidate</title>',
    '<desc id="desc">Two unequal dips repeat over 39.794 days. Kepler observations follow predictions from a fit to the first 12 eclipses. Eleven later events landed within 48 seconds. The last was 3.34 minutes early.</desc>',
    '<rect width="1600" height="1170" fill="#0c1829"/>',
]


def text(x, y, value, size=23, color=INK, weight=400, anchor="start", family=BODY):
    svg.append(f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{anchor}" font-family="{family}" font-size="{size}" font-weight="{weight}" fill="{color}">{escape(value)}</text>')


def line(x, y, z, w, color=RULE, width=1):
    svg.append(f'<path d="M{x:.2f},{y:.2f} L{z:.2f},{w:.2f}" stroke="{color}" stroke-width="{width}"/>')


def circle(x, y, radius, color, alpha=1.0):
    svg.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{radius}" opacity="{alpha}" fill="{color}"/>')


def label(x, y, value, color=MID):
    text(x, y, value, 21, color, 700, family=MONO)


obs = [r for r in read_rows("photometry.csv") if r["split"] == "late"]
events = sorted([r for r in read_rows("events.csv") if r["used_for_early_fit"] == "False"],
                key=lambda r: float(r["forecast_BJD_TDB"]))
models = json.loads((DATA / "models.json").read_text())
v = models["early"]["parameters"]
clk = models["full"]["clock_bkjd"]
times = {(int(r["orbit"]), r["eclipse"]): float(r["forecast_BJD_TDB"]) for r in events}
require_counts = (len(events) == 12 and len(obs) == 235 and len(times) == 12)
if not require_counts:
    raise ValueError("Input changed")

label(72, 61, "EIGENORBIT   /   OBSERVING NOTES", A)
text(1528, 61, "KEPLER    /    KIC 5879104", 21, MID, 700, "end", MONO)
line(72, 88, 1528, 88)
text(72, 161, "Two eclipses in one orbit", 63, INK, 700)
text(72, 209, "The deeper dip repeats every 39.794 days. The time between eclipses is strikingly uneven.", 28, MID)
first, last = 97, 1503
middle = first + (last - first) * clk["gap"] / clk["p"]
line(first, 278, middle, 278, B, 3)
line(middle, 278, last, 278, A, 3)
for x, family, name, color in [(first, "A", "Deep", A), (middle, "B", "Shallow", B), (last, "A", "Deep", A)]:
    circle(x, 278, 22, color)
    text(x, 286, family, 24, "#0c1829", 700, "middle")
    text(x, 329, name, 21, color, 700, "middle")
for x, value in [((first + middle)/2, "8.495 days"), ((middle + last)/2, "31.300 days")]:
    svg.append(f'<rect x="{x-82:.2f}" y="260" width="164" height="36" fill="#0c1829"/>')
    text(x, 286, value, 23, INK, 700, "middle")
line(72, 360, 1528, 360)
text(72, 408, "Measured starlight", 35, INK, 700)
circle(844, 397, 5.5, MID)
text(863, 405, "Later Kepler data", 22, MID)
line(1113, 396, 1156, 396, INK, 3.5)
text(1170, 405, "Prediction from early eclipses", 22, MID)
text(72, 450, "Light remaining (%)", 21, MID)
for j, color in enumerate([A, B]):
    family = "AB"[j]
    start = [151, 873][j]
    width = 640
    x = lambda hour: start + width*(hour+5.75)/11.5
    y = lambda fraction: 493 + (1-fraction)*1070
    for tick in [80, 85, 90, 95, 100]:
        pos = y(tick/100)
        line(start, pos, start + width, pos, RULE, 1.4)
        text(start - 16, pos + 7, str(tick), 20, MID, 400, "end", MONO)
    for tick in [-4, -2, 0, 2, 4]:
        line(x(tick), 478, x(tick), 725, RULE, 1)
        text(x(tick), 755, f"{tick:+d}" if tick else "0", 20, MID, 400, "middle", MONO)
    for row in obs:
        if row["family"] == family:
            mid = times[int(row["cycle"]), family]
            hour = (float(row["bjd_tdb"]) - mid) * 24
            value = float(row["relative_flux"])
            if not (-5.75 <= hour <= 5.75 and 0.78 < value < 1.02):
                raise ValueError("Data outside plot range")
            circle(x(hour), y(value), 3.7, color, 0.83)
    # Evaluate the fitted, exposure-averaged brightness continuously about its minimum.
    hour = np.linspace(-5.75, 5.75, 441)
    shift = v[5] + v[7]*j
    grid = hour / 24 + shift
    model = orbit.inputs([dict(n=10, fam=j, x=grid, y=grid*0, noise=1.)], 13)
    curve = 1 - orbit.predict(v, model, 84)
    points = " ".join(f"{x(t):.2f},{y(f):.2f}" for t, f in zip(hour, curve))
    svg.append(f'<polyline fill="none" stroke="{INK}" stroke-width="2.7" points="{points}"/>')
    text(start + 13, 680, ["A   Deep", "B   Shallow"][j], 24, color, 700)
text(800, 795, "Hours from predicted eclipse center", 23, MID, 400, "middle")
line(72, 830, 1528, 830)
text(72, 878, "How close was the timing?", 35, INK, 700)
text(72, 925, "11 of 12", 37, A, 700)
text(229, 925, "within 48 seconds", 25, INK)
text(72, 967, "Largest miss", 23, MID)
text(72, 1009, "3 min 20 s early", 32, B, 700)
text(567, 875, "Observed minus predicted time (minutes)", 22, MID)
x0, x1 = 640, 1518
ty = lambda value: 934 - value*29.5
svg.append(f'<rect x="{x0}" y="{ty(0.8)}" width="{x1-x0}" height="{ty(-0.8)-ty(0.8)}" fill="#123a4b"/>')
for tick in [1, 0, -1, -2, -3]:
    line(x0, ty(tick), x1, ty(tick), DIM if tick == 0 else RULE, 1.3)
    text(x0 - 13, ty(tick) + 7, str(tick), 19, MID, 400, "end", MONO)
for i, row in enumerate(events):
    px = x0 + (i+0.5)*(x1-x0)/12
    error = float(row["timing_offset_minutes"])
    hue = A if row["eclipse"] == "A" else B
    line(px, ty(0), px, ty(error), hue, 3)
    circle(px, ty(error), 6.6, hue)
    text(px, 1066, row["orbit"] + row["eclipse"], 19, MID, 400, "middle", MONO)
text(640, 1097, "Orbit number and eclipse, in time order", 19, DIM)
line(72, 1115, 1528, 1115)
text(72, 1150, "Kepler Bonus background photometry at MAST   /   12 early and 12 later eclipses   /   Retrospective orbital fit", 21, MID)
svg.append("</svg>")
Path(__file__).with_name("eclipses.svg").write_text("\n".join(svg) + "\n", encoding="utf-8")
