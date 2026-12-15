"""Draw the actual Kepler image pixels and sky-position test, without smoothing."""
import csv
from html import escape
import math
from pathlib import Path
import xml.etree.ElementTree as ET


def read(stem):
    with (Path(__file__).parent / "data" / (stem + ".csv")).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def key(row):
    return int(row["quarter"]), int(row["orbit"]), row["eclipse"]


def color(amount):
    """Fixed square-root stretch in electrons per second."""
    if amount < 0:
        return "#404968"
    p = min(math.sqrt(amount/400), 1)
    a, b, c = (18, 46, 65), (25, 179, 173), (255, 239, 132)
    t = min(1., 2*p)
    if p >= .5:
        a, b, t = b, c, 2*p-1
    return "#" + "".join(f"{round(l*(1-t)+r*t):02x}" for l, r in zip(a, b))


def render():
    pixels = read("image-pixels")
    tests = sorted([r for r in read("image-tests") if r["case"] == "forecast" and r["baseline"] == "line"],
                   key=lambda v: float(v["bkjd"]))
    alternative = {key(v): v for v in read("offsets") if
                   (v["source_quarter"], v["source_orbit"], v["source_eclipse"]) == ("6", "10", "A")}
    assert len(pixels) == 680 and len(alternative) == len(tests) == 24
    other_wins = sum(float(v["projected_r2"]) > float(v["target_r2"]) for v in alternative.values())
    assert other_wins == 7
    parts = []
    add = parts.append
    ink, soft, gray = "#102d43", "#436075", "#d9e4ea"
    green, red, orange = "#00756b", "#a94025", "#ff9d66"

    def text(x, y, label, size=18, col=ink, weight=400, anchor="start"):
        add(f'<text x="{x:.2f}" y="{y:.2f}" fill="{col}" font-size="{size}" '
            f'font-family="Segoe UI,Arial,sans-serif" text-anchor="{anchor}" '
            f'font-weight="{weight}">{escape(str(label))}</text>')

    def box(x, y, w, h, col):
        add(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{col}"/>')

    def dot(x, y, rad, fill, outline="none", thick=0):
        add(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{rad}" fill="{fill}" '
            f'stroke="{outline}" stroke-width="{thick}"/>')

    def host(x, y):
        dot(x, y, 7, "none", "#0c2437", 5.2)
        dot(x, y, 7, "none", "#fff", 2.6)

    def neighbor(x, y):
        add(f'<path d="M{x:.2f},{y-7:.2f}l7,7 -7,7 -7,-7Z" fill="none" stroke="{orange}" stroke-width="2.6"/>')

    add('<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="1224" viewBox="0 0 1200 1224" '
        'role="img" aria-labelledby="title desc">')
    add('<title id="title">Twenty-four Kepler eclipses of candidate binary KIC 5879104</title>')
    add('<desc id="desc">Pixels in 24 difference images show flux loss near the white target circle, '
        'away from the nearby giant. The lower chart compares how well two sky positions match each image. '
        'An alternative fits seven events slightly better on channel 24, but loses on all other channels.</desc>')
    box(0, 0, 1200, 1224, "#ffffff")
    text(45, 42, "KEPLER    /    KIC 5879104    /    ECLIPSING BINARY CANDIDATE", 17, green, 700)
    text(44, 95, "Where did the light disappear?", 45, ink, 700)
    text(45, 130, "24 eclipse images from nine quarters. Brighter pixels lost more light during the eclipse.", 21, soft)
    box(44, 151, 1112, 48, "#102e41")
    host(68, 175)
    text(86, 181, "KIC 5879104", 18, "#fff", 600)
    neighbor(264, 175)
    text(282, 181, "Nearby giant", 18, "#fff", 600)
    text(502, 181, "Loss in electrons/s", 17, "#fff")
    for j, (val, label) in enumerate(((-1, "<0"), (0, "0"), (25, "25"), (100, "100"), (400, "400"))):
        x = 700 + 90*j
        box(x, 164, 25, 22, "#93adbd")
        box(x+1, 165, 23, 20, color(val))
        text(x+32, 181, label, 16, "#fff")

    for index, record in enumerate(tests):
        q, n, e = key(record)
        rows = [v for v in pixels if key(v) == (q, n, e)]
        first = rows[0]
        assert int(record["pixels"]) == len(rows)
        w, h = int(first["width"]), int(first["height"])
        step = 23
        cx, cy = 133 + index % 6 * 187, 289 + index // 6 * 162
        x0, y0 = cx - w * step / 2, cy - h * step / 2
        box(cx-87, cy-63, 174, 126, "#edf3f6")
        for v in rows:
            x = x0 + int(v["column"])*step
            y = y0 + (h-1-int(v["row"]))*step
            box(x+.45, y+.45, step-.9, step-.9, color(float(v["lost_e_per_s"])))
        for k, symbol in (("giant", neighbor), ("target", host)):
            x = x0 + (float(first[k+"_x"])+.5)*step
            y = y0 + (h-.5-float(first[k+"_y"]))*step
            symbol(x, y)
        text(cx, cy+85, f"Q{q}   /   {n}{e}".replace("-", "−"), 18, ink, 600, "middle")
    text(45, 898, "Labels give the quarter and orbit. A is the deeper eclipse and B is the shallower one.", 17, soft)
    text(45, 940, "How well does each sky position fit?", 26, ink, 700)
    text(45, 970, "Share of image variation explained by the star’s predicted pixel pattern", 18, soft)
    dot(781, 933, 6, green)
    text(796, 939, "KIC 5879104", 17, green, 600)
    box(933, 927, 11, 11, red)
    text(955, 939, "9.34″ alternative", 17, red, 600)
    for i in (0, .5, 1.):
        y = 1110 - 114*i
        box(105, y, 1042, 1.5, gray)
        text(91, y+5, str(int(i*100))+"%", 15, soft, 400, "end")
    for i, v in enumerate(tests):
        a = alternative[key(v)]
        x = 126 + i*43.5
        t = 1110 - 114*float(a["target_r2"])
        p = 1110 - 114*float(a["projected_r2"])
        dot(x-6, t, 5, green)
        box(x+1.5, p-4.5, 9, 9, red)
        text(x, 1134, str(i+1), 15, soft, 400, "middle")
    text(45, 1167, "Events follow the image order above. The alternative fits seven events slightly better, all in Q2 and Q6.", 17, ink, 600)
    text(45, 1198, "NASA Kepler   /   Detector coordinates   /   Shared square-root color scale   /   Pale gray marks missing pixels and margins.", 16, soft)
    add("</svg>")
    result = "".join(parts)
    ET.fromstring(result)
    return result


if __name__ == "__main__":
    print(render())
