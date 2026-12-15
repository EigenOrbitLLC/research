"""Draw all measured Gaia G visits and the restricted detector comparison from gaia.py."""
from html import escape
from pathlib import Path
import xml.etree.ElementTree as ET

import numpy as np

from gaia import TARGET, group_rows


def render():
    group = group_rows()
    rows = group[TARGET]
    epoch, = [i for i, r in enumerate(rows) if r["transit_id"] == "22147002352296436"]
    assert len(rows) == 85 and epoch == 2
    paper, ink, muted, teal, orange = "#ffffff", "#102f47", "#465f71", "#00796b", "#b95616"
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1240" height="810" '
           'viewBox="0 0 1240 810" role="img" aria-labelledby="title desc">',
           '<title id="title">KIC 5879104 in 85 Gaia visits</title>',
           '<desc id="desc">The only predicted eclipse, on visit 3, is the faintest observed '
           'in G and remains the faintest with flagged detector readings excluded. '
           'Four other visits with large brightenings move closer to baseline.</desc>']

    def box(x, y, w, h, color, radius=0):
        svg.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
                   f'rx="{radius}" fill="{color}"/>')

    def label(x, y, value, size=20, color=ink, weight=400, align="start"):
        svg.append(f'<text x="{x:.2f}" y="{y:.2f}" font-family="Segoe UI,Arial,sans-serif" '
                   f'font-size="{size}" font-weight="{weight}" text-anchor="{align}" '
                   f'fill="{color}">{escape(str(value))}</text>')

    def line(x, y, u, v, color, w=1):
        svg.append(f'<path d="M{x:.2f} {y:.2f}L{u:.2f} {v:.2f}" fill="none" '
                   f'stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>')

    def point(x, y, r, color):
        svg.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{color}"/>')

    box(0, 0, 1240, 810, paper)
    label(48, 44, "EIGENORBIT    /    STELLAR ECLIPSES", 17, teal, 700)
    label(1192, 44, "KIC 5879104    /    GAIA DR4", 17, muted, 600, "end")
    label(46, 102, "Gaia’s faintest visit fell in the predicted eclipse", 42, ink, 700)
    label(48, 145, "Each point is one visit. Vertical position shows brightness relative to other visits.", 22, muted)
    xx = lambda i: 125 + 1044 * i / 84
    yy = lambda z: 390 - 42 * z
    box(xx(epoch)-10, yy(4.25), 20, 8.5*42, "#fcf1e8", 8)
    for value in range(-4, 5, 2):
        y = yy(value)
        line(109, y, 1187, y, "#98aab4" if not value else "#dde6eb", 1.4)
        label(90, y+6, f"{value:+d}%".replace("-", "−") if value else "0%", 19, muted, 400, "end")
    for x, n, col in [(113, "Gaia G · 85 visits", ink),
                      (362, "Unflagged detectors · 83 visits", teal)]:
        point(x, 187, 5, col)
        label(x+13, 194, n, 19, ink, 600)
    label(1184, 194, "Brighter ↑", 18, muted, 600, "end")
    for i, row in enumerate(rows):
        x = xx(i)
        obs, clean = -100*row["g_loss"], -100*row["clean_loss"]
        assert abs(obs) <= 4.2
        kept = row["clean_detectors"] >= 5
        if kept:
            assert abs(clean) <= 4.2
            line(x, yy(obs), x, yy(clean), "#a6c8c4" if i != epoch else orange, 2)
        point(x, yy(obs), 6 if i == epoch else 4, orange if i == epoch else ink)
        if kept:
            point(x, yy(clean), 6 if i == epoch else 3.4, teal)
    label(172, 502, "−2.59%  Unflagged", 20, teal, 650)
    label(172, 537, "−3.33%  Gaia G", 20, orange, 650)
    label(172, 468, "3 DEC 2014", 17, muted, 650)
    label(1184, 545, "Fainter ↓", 18, muted, 600, "end")
    for j in (1, 10, 20, 30, 40, 50, 60, 70, 80, 85):
        label(xx(j-1), 594, j, 17, muted, 500, "middle")
    label(647, 627, "Visit number in time order", 19, muted, 600, "middle")
    line(48, 654, 1192, 654, "#cbd9e0")
    tid = rows[epoch]["time_tcb"]
    for j, (s, pool) in enumerate(group.items()):
        match, = [r for r in pool if abs(r["time_tcb"]-tid)*86400 < 2]
        x = 48 + j*235
        label(x, 697, "KIC 5879104" if s == TARGET else f"Neighbor {j}", 21, ink, 600)
        val = -100*match["detector_loss"]
        label(x, 742, f"{val:+.2f}%".replace("-", "−"), 33, orange if s == TARGET else ink, 700)
    label(48, 786, "Same visit, all available detectors. Neighbors follow the table order below.", 19, muted)
    svg.append("</svg>")
    text = "".join(svg) + "\n"
    ET.fromstring(text)
    return text


if __name__ == "__main__":
    path = Path(__file__).with_name("gaia.svg")
    with path.open("w", encoding="utf-8", newline="\n") as f:
        f.write(render())
