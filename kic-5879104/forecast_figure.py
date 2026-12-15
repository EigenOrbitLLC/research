"""Draw the forecast comparison from the tables bundled with this release."""
from collections import Counter
from pathlib import Path
import csv
import html
import xml.etree.ElementTree as ET


def read(name):
    with (Path(__file__).parent / "data" / name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def render():
    events = read("events.csv")
    data = [x for x in read("photometry.csv") if x["split"] == "late"]
    tests = [x for x in read("forecast-shape.csv") if x["case"] == "on" and x["column"] == "FLUX"]
    assert len(data) == 235 and Counter(x["family"] for x in tests) == {"A": 6, "B": 6}
    ink = "#102f47"
    soft = "#425f72"
    grid = "#d7e1ea"
    mark = "#00796b"
    white = "#ffffff"
    pieces = []
    add = pieces.append

    def text(x, y, s, size=18, color=ink, weight=400, align="start"):
        add(f'<text x="{x:.2f}" y="{y:.2f}" font-family="Segoe UI,Arial,sans-serif" '
            f'text-anchor="{align}" font-size="{size}" fill="{color}" '
            f'font-weight="{weight}">{html.escape(s)}</text>')

    def rect(x, y, w, h, color, radius=0):
        add(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
            f'fill="{color}" rx="{radius}"/>')

    def dot(x, y, r=3.2):
        add(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{ink}" stroke="white" stroke-width="0.8"/>')

    add('<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="1220" '
        'viewBox="0 0 1280 1220" role="img" aria-labelledby="title detail">')
    add('<title id="title">KIC 5879104. Twelve later eclipses predicted from twelve early ones.</title>')
    add('<desc id="detail">Each row shows observed light as dots and a green prediction calculated from '
        'earlier Kepler data. The deeper A and shallower B events match the forecast. Across the full '
        '38-hour windows, even the best pair of jumps gave at least 3.51 times the RMS residual in FLUX.</desc>')
    rect(0, 0, 1280, 1220, white)
    text(48, 45, "EIGENORBIT     /     STELLAR ECLIPSES", 17, mark, 700)
    text(1230, 45, "KIC 5879104     /     KEPLER", 17, soft, 600, "end")
    text(46, 105, "Twelve eclipses predicted from the first twelve", 45, ink, 700)
    text(48, 145, "The early orbit fixes when the star should dim, by how much and for how long.", 23, soft)
    dot(54, 188, 5)
    text(70, 195, "Observed light", 18, ink, 600)
    rect(248, 186, 36, 4, mark)
    text(297, 195, "Early prediction", 18, ink, 600)
    text(1230, 195, "Error ratio = two jumps / predicted eclipse", 18, soft, 500, "end")
    for col, family in enumerate("AB"):
        start = 48 + 610 * col
        x0 = start + 129
        x1 = start + 465
        rect(start, 218, 574, 49, "#eef5f6", 6)
        text(start + 14, 250, family + ("    Deeper eclipse" if not col else "    Shallower eclipse"), 22, ink, 700)
        text(start + 559, 249, "Error ratio", 17, soft, 500, "end")
        group = [x for x in tests if x["family"] == family]
        for j, r in enumerate(group):
            event = events[int(r["event"])]
            number = r["orbit"]
            assert (event["orbit"], event["eclipse"]) == (number, family)
            rows = [p for p in data if p["cycle"] == number and p["family"] == family]
            assert len(rows) == int(event["points"])
            origin = float(event["forecast_BJD_TDB"])
            y0 = 297 + j * 114

            def pos(h):
                return x0 + (h + 5.5) * (x1 - x0) / 11.00

            def vert(f):
                return y0 + (1 - f) * 343

            rect(start, y0 + 89, 574, 1, grid)
            for frac in (1.0, 0.9, 0.8):
                rect(x0, vert(frac), x1 - x0, 1, grid)
                text(x0 - 8, vert(frac) + 5, str(round(100 * frac)), 14, soft, 400, "end")
            rect(pos(0), y0 - 5, 1, 83, "#b5c6ce")
            text(start + 4, y0 + 26, "Q" + event["Kepler_quarter"], 20, ink, 700)
            text(start + 4, y0 + 50, "Orbit " + number, 15, soft)
            last = None
            for v in rows:
                h = (float(v["bjd_tdb"]) - origin) * 24
                assert -5.5 <= h <= 5.5
                if last is not None and h - last[0] <= 0.6:
                    add(f'<path d="M{pos(last[0]):.2f},{vert(last[1]):.2f} '
                        f'L{pos(h):.2f},{vert(float(v["early_prediction"])):.2f}" '
                        f'fill="none" stroke="{mark}" stroke-width="4.7" stroke-linecap="round"/>')
                last = h, float(v["early_prediction"])
            for v in rows:
                dot(pos((float(v["bjd_tdb"]) - origin) * 24), vert(float(v["relative_flux"])), 3.5)
            ratio = float(r["two_rms"]) / float(r["orbit_rms"])
            text(start + 558, y0 + 43, f"{ratio:.2f}×", 22, mark, 700, "end")
        for h in (-4, -2, 0, 2, 4):
            text(pos(h), 989, f"{h:+d}" if h else "0", 16, soft, 500, "middle")
        text((x0 + x1) / 2, 1018, "Hours from predicted center", 18, ink, 600, "middle")
    rect(48, 1048, 1184, 118, "#eef5f6", 10)
    text(68, 1081, "The vertical scale shows percent of usual light. Each panel covers the central eleven hours.", 19, ink, 600)
    text(68, 1114, "Ratios above 1 favor the early prediction. We compare RMS errors across 38 hours in Kepler Bonus FLUX.", 18, soft)
    text(68, 1145, "The graphs show the published local measurements. Missing samples leave gaps in the prediction line.", 18, soft)
    text(48, 1199, "Kepler Bonus background light curve    /    NASA Kepler    /    Retrospective test on quarters 11–17", 16, soft)
    add('</svg>')
    content = "".join(pieces)
    ET.fromstring(content)
    return content


if __name__ == "__main__":
    print(render())
