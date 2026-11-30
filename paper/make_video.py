"""Builds a ~105 s captioned explainer video (1080x1080, 30 fps, no audio) for the OEIS no-three-in-line terms.

Story order: why we did this -> the puzzle on a square grid -> counting each shape once -> the 3 x 3 worked example ->
the second kind of grid (triangle-shaped) -> where gcd comes in -> why the sequences had stopped -> how we extended them
-> results -> why 500, and which terms were the easy part -> how sure we are -> checks -> who can use it -> the big open
question, which this doesn't solve.
Run:  python paper/make_video.py      (needs matplotlib and ffmpeg on PATH)
All numbers come from the b-files and from the computations in make_onepager.py.
"""
import math
import subprocess
from itertools import combinations
from math import comb
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import make_onepager as op

HERE = Path(__file__).resolve().parent
OUT = HERE / "oeis_explainer.mp4"
FPS, SIZE_IN, DPI = 30, 7.2, 150          # 7.2 in x 150 dpi = 1080 px
INK, INK2, MUTED, NEW, OLD, GRID, BAD = op.INK, op.INK2, op.MUTED, op.NEW, op.OLD, op.GRID, op.BAD

DATA = {sid: op.read_bfile(sid) for sid, *_ in op.SEQS}
NEWT = {sid: sorted(n for n in DATA[sid] if n > pub) for sid, _, _, _, pub in op.SEQS}
TOTAL = sum(len(v) for v in NEWT.values())
N_ALL, GOOD3, FIX3, CLASSES3 = op.square3_example()
FX = [f for _, f in FIX3]
N500 = 500 * 501 // 2


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def text(fig, x, y, s, size=14, color=INK, alpha=1.0, weight="normal", ha="left", va="center"):
    fig.text(x, y, s, fontsize=size, color=color, alpha=alpha, fontweight=weight, ha=ha, va=va, linespacing=1.35)


def title(fig, s, y=0.9, size=19):
    text(fig, 0.5, y, s, size=size, weight="bold", ha="center")


def square_axes(fig, rect, n):
    ax = fig.add_axes(rect)
    ax.set_xlim(-0.7, n - 0.3); ax.set_ylim(-0.7, n - 0.3); ax.set_aspect("equal"); ax.axis("off")
    return ax


def draw_square(ax, n, chosen=(), color=NEW, big=19, small=9, alpha=1.0):
    for x in range(n):
        for y in range(n):
            on = (x, y) in chosen
            ax.plot(x, y, "o", color=color if on else "white", markeredgecolor=color if on else MUTED,
                    markersize=big if on else small, markeredgewidth=1.4, alpha=alpha if on else 1.0)


def draw_tri(ax, n, chosen=(), big=19, small=9):
    ax.set_xlim(-(n - 1) / 2 - 0.7, (n - 1) / 2 + 0.7); ax.set_ylim(-(n - 1) * 0.866 - 0.7, 0.7)
    ax.set_aspect("equal"); ax.axis("off")
    for p in op.tri_points(n):
        x, y = op.xy(p, n)
        on = p in chosen
        ax.plot(x, y, "o", color=NEW if on else "white", markeredgecolor=NEW if on else MUTED,
                markersize=big if on else small, markeredgewidth=1.4)


def bullets(fig, items, s, start=0.5, step=0.9, y0=0.7, dy=0.13, size=14):
    for i, line in enumerate(items):
        a = ease((s - start - step * i) / 0.5)
        text(fig, 0.08, y0 - i * dy, "•", size=size + 4, color=NEW, alpha=a, weight="bold")
        text(fig, 0.12, y0 - i * dy, line, size=size, alpha=a)


# ------------------------------------------------ scenes ------------------------------------------------
def s_title(fig, s):
    text(fig, 0.5, 0.62, "A small contribution\nto an old puzzle", size=25, weight="bold", ha="center", alpha=ease(s / 0.8))
    text(fig, 0.5, 0.47, f"{TOTAL} new terms for 8 sequences in the OEIS,\nthe On-Line Encyclopedia of Integer "
         "Sequences", size=15, color=INK2, ha="center", alpha=ease((s - 0.6) / 0.8))
    text(fig, 0.5, 0.2, "EigenOrbit Research", size=12, color=MUTED, ha="center", alpha=ease((s - 1.2) / 0.8))


def s_why(fig, s):
    title(fig, "Why we did this", y=0.86, size=20)
    bullets(fig, ["We set aside some of our compute\nfor open mathematics.",
                  "Our founder pointed AI agents at\nwell-defined gaps in the OEIS.",
                  "We publish only what independent\nprograms confirm."], s, start=0.4, step=1.4, y0=0.68, dy=0.17,
            size=15)


VALID = op.SQ_EXAMPLE
SLANT = op.SQ_BAD


def s_puzzle(fig, s):
    title(fig, "The puzzle", y=0.93)
    text(fig, 0.5, 0.855, "Put dots on a square grid so that\nno three dots are on one straight line", size=15,
         ha="center", color=INK2)
    ax = square_axes(fig, [0.2, 0.17, 0.6, 0.6], 5)
    if s < 3.2:
        draw_square(ax, 5, VALID[:min(4, int(s / 0.55) + 1)])
        if s > 2.4:
            text(fig, 0.5, 0.1, "✓  allowed", size=16, color=NEW, weight="bold", ha="center")
    else:
        u = s - 3.2
        draw_square(ax, 5, SLANT[:min(3, int(u / 0.45) + 1)], color=INK)
        if u > 1.4:
            a = ease((u - 1.4) / 0.5)
            ax.plot([-0.5, 4.5], [0.75, 3.25], color=BAD, linewidth=4, alpha=a, solid_capstyle="round", zorder=0)
            text(fig, 0.5, 0.1, "✗  three on one line, even a slanted one", size=15, color=BAD, weight="bold",
                 ha="center", alpha=a)


def s_symmetry(fig, s):
    title(fig, "Turning or flipping the grid\ndoesn't make a new answer", y=0.88, size=18)
    ax = square_axes(fig, [0.2, 0.17, 0.6, 0.6], 5)
    c = 2.0
    if s < 2.2:
        th = math.pi / 2 * ease((s - 0.4) / 1.4)
        pts = [(c + (x - c) * math.cos(th) - (y - c) * math.sin(th), c + (x - c) * math.sin(th) + (y - c) * math.cos(th))
               for x, y in VALID]
        label = "a quarter turn"
    else:
        f = 1 - 2 * ease((s - 2.6) / 1.2)
        pts = [(c + (x - c) * f, y) for x, y in [(c - (y - c), c + (x - c)) for x, y in VALID]]
        label = "a mirror flip"
    draw_square(ax, 5)
    for x, y in pts:
        ax.plot(x, y, "o", color=NEW, markersize=19)
    text(fig, 0.5, 0.1, label + "  →  still the same shape, counted once", size=15, color=INK2, ha="center")


def s_square_example(fig, s):
    title(fig, "Smallest case: a 3 × 3 grid, 4 dots", y=0.93, size=18)
    text(fig, 0.5, 0.86, f"{N_ALL} ways to place them  ·  {len(GOOD3)} have no three in a line", size=14,
         color=INK2, ha="center")
    shown = min(len(CLASSES3), int(max(0.0, s - 0.5) / 0.22)) if s > 0.5 else 0
    for i, (canon, members) in enumerate(CLASSES3[:shown]):
        r, cidx = divmod(i, 5)
        ax = square_axes(fig, [0.06 + cidx * 0.18, 0.6 - r * 0.17, 0.16, 0.13], 3)
        draw_square(ax, 3, set(canon), big=12, small=5)
        text(fig, 0.14 + cidx * 0.18, 0.585 - r * 0.17, f"×{len(members)}", size=12, color=INK2, ha="center")
    if s > 4.4:
        a = ease((s - 4.4) / 0.6)
        text(fig, 0.5, 0.2, f"{len(GOOD3)} placements, but only {len(CLASSES3)} different shapes", size=17,
             weight="bold", ha="center", alpha=a)
        text(fig, 0.5, 0.12, f"so the answer for the 3 × 3 grid is a(3) = {len(CLASSES3)}", size=14, color=INK2,
             ha="center", alpha=a)


TRI_PICK = op.TRI_EXAMPLE


def s_families(fig, s):
    title(fig, "Same rule, two kinds of grid", y=0.93, size=19)
    draw_square(square_axes(fig, [0.05, 0.45, 0.42, 0.38], 5), 5, VALID, big=16, small=8)
    draw_tri(fig.add_axes([0.53, 0.45, 0.42, 0.38]), 5, TRI_PICK if s > 1.6 else (), big=16, small=8)
    text(fig, 0.26, 0.4, "Square grids, n × n", size=15, weight="bold", ha="center", va="top")
    text(fig, 0.26, 0.345, "4, 5, 6 or 7 dots\nA235455 – A235458", size=13, color=INK2, ha="center", va="top")
    a = ease((s - 1.4) / 0.6)
    text(fig, 0.74, 0.4, "Triangle-shaped grids", size=15, weight="bold", ha="center", va="top", alpha=a)
    text(fig, 0.74, 0.345, "rows of 1, 2, …, n points\n3, 4, 5 or 6 dots\nA234351 – A234354", size=13, color=INK2,
         ha="center", va="top", alpha=a)
    b = ease((s - 3.2) / 0.6)
    text(fig, 0.5, 0.1, "8 sequences. Each one: a(n) = the number of different\nshapes on the grid of size n",
         size=14, ha="center", alpha=b)


def grid_axes7x5(fig):
    ax = fig.add_axes([0.1, 0.3, 0.8, 0.5])
    ax.set_xlim(-0.6, 6.6); ax.set_ylim(-0.6, 4.6); ax.set_aspect("equal"); ax.axis("off")
    for x in range(7):
        for y in range(5):
            ax.plot(x, y, "o", color="white", markeredgecolor=MUTED, markersize=8, markeredgewidth=1.3)
    return ax


def s_gcd(fig, s):
    title(fig, "Where gcd comes in", y=0.92, size=19)
    ax = grid_axes7x5(fig)
    if s < 4.3:
        q, mids, label = (6, 4), [(3, 2)], "gcd(6, 4) − 1 = 1 grid point in between"
    else:
        q, mids, label = (6, 3), [(2, 1), (4, 2)], "gcd(6, 3) − 1 = 2 grid points in between"
    ax.plot([0, q[0]], [0, q[1]], color=GRID, linewidth=3, zorder=0)
    ax.plot(0, 0, "o", color=NEW, markersize=17); ax.plot(*q, "o", color=NEW, markersize=17)
    a = ease(((s if s < 4.3 else s - 4.3) - 0.8) / 0.6)
    for m in mids:
        ax.plot(*m, "o", color=BAD, markersize=15, alpha=a)
    text(fig, 0.5, 0.84, label, size=15, color=INK, ha="center", alpha=a)
    b = ease((s - 1.6) / 0.6)
    text(fig, 0.5, 0.2, "Each point in between makes a bad triple, so for 3 dots\nthe count is an exact gcd sum "
         "(formula by David Bevan, 2012)", size=13, color=INK2, ha="center", alpha=b)


def s_why_stopped(fig, s):
    title(fig, "Why did they stop at 14 and 17?", y=0.9, size=19)
    text(fig, 0.5, 0.82, "The entries don't say. Our best reading:", size=13, color=MUTED, ha="center")
    bullets(fig, ["All four sequences in each family stop\nat the same n",
                  "Listing every placement explodes:\n6 dots at side 17 is about 16 billion",
                  "7 dots on a 14 × 14 grid is\nabout 2 trillion",
                  "So the hardest case likely set the limit"], s, start=0.5, step=1.5, y0=0.7, dy=0.15, size=14)


def s_how(fig, s):
    title(fig, "How we extended them", y=0.9, size=19)
    a = ease((s - 0.3) / 0.6)
    fig.patches.append(plt.Rectangle((0.06, 0.66), 0.88, 0.15, transform=fig.transFigure, facecolor="#eef4fc",
                                     edgecolor=NEW, linewidth=1.5, alpha=a))
    text(fig, 0.5, 0.735, "shapes  =  ( all placements  +  placements each turn or\nflip leaves unchanged )  ÷  "
         "number of symmetries", size=14, ha="center", alpha=a)
    bullets(fig, ["All placements: published tables (Hardin;\nSloane & Bevan for 3 dots), some recounted",
                  "Left unchanged: rare and quick to count.\nWe counted them with two separate programs",
                  "The division must come out exact.\nIt did, every time"], s, start=1.4, step=1.6, y0=0.52,
            dy=0.16, size=14)


def s_bars(fig, s):
    title(fig, "We extended all 8 sequences", y=0.92, size=18)
    g = ease((s - 0.6) / 2.6)
    text(fig, 0.5, 0.845, f"+{round(TOTAL * g)} new terms", size=22, color=NEW, weight="bold", ha="center")
    ax = fig.add_axes([0.36, 0.2, 0.52, 0.57])
    order = list(reversed(op.SEQS))
    for yi, (sid, grid, k, gsz, pub) in enumerate(order):
        first, last = min(DATA[sid]), max(DATA[sid])
        ax.barh(yi, pub - first + 1, left=first, height=0.6, color=OLD, edgecolor="white", linewidth=2)
        end = pub + 1 + (last - pub - 1) * g if last > pub + 1 else pub + 1 + g
        ax.barh(yi, max(0.0, end - (pub + 1)) + (0.6 if g > 0 else 0), left=pub + 1, height=0.6, color=NEW,
                edgecolor="white", linewidth=2)
        shape = "triangle" if grid == "triangular" else "square"
        ax.text(-0.03, yi, f"{sid}  {shape}, {k} dots", ha="right", va="center", fontsize=12, color=INK,
                transform=ax.get_yaxis_transform())
        if g > 0.98:
            ax.text(last * 1.12, yi, f"to {last}", va="center", fontsize=12, color=INK2)
    ax.set_xscale("log"); ax.set_xlim(1.6, 2500); ax.set_ylim(-0.6, 7.6); ax.set_yticks([])
    ax.set_xticks([2, 10, 100, 500]); ax.set_xticklabels(["2", "10", "100", "500"])
    ax.tick_params(axis="x", colors=INK2, labelsize=12, length=0)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.set_xlabel("grid size n", fontsize=12, color=INK2)
    text(fig, 0.3, 0.095, "■ already known", size=13, color=OLD)
    text(fig, 0.6, 0.095, "■ new (ours)", size=13, color=NEW)


def s_checks(fig, s):
    title(fig, "How we know they're right", y=0.86, size=19)
    checks = ["Two separate programs agree on every symmetric count",
              "Every division comes out exact (a sanity check)",
              "Every value already in the OEIS is reproduced",
              "A brute-force recount matches, up to n = 22"]
    for i, c in enumerate(checks):
        a = ease((s - 0.4 - 0.8 * i) / 0.5)
        text(fig, 0.1, 0.66 - i * 0.12, "✓", size=22, color=NEW, weight="bold", alpha=a)
        text(fig, 0.17, 0.66 - i * 0.12, c, size=14, alpha=a)
    text(fig, 0.5, 0.12, "Not yet reviewed by the OEIS editors", size=12, color=MUTED, ha="center",
         alpha=ease((s - 3.6) / 0.6))


def s_why500(fig, s):
    n3 = len(NEWT["A234351"])
    title(fig, "Why stop at n = 500?", y=0.88, size=19)
    bullets(fig, ["For 3 dots, the full count was already\npublished to n = 500 (Sloane, 2016)",
                  "We added the symmetry step, and our\nown gcd count agrees with theirs",
                  f"That's {n3} of our {TOTAL} terms: the easy\npart. The other {TOTAL - n3} needed search.",
                  "Past 500 we'd have one count, not two.\nAnyone can push it further now."], s, start=0.4,
            step=1.5, y0=0.7, dy=0.15, size=14)


def s_sure(fig, s):
    title(fig, "How sure are we?", y=0.9, size=20)
    g = ease((s - 0.5) / 1.6)
    for i, (n, label, col) in enumerate([(504, "independent recount of everything,\nraw totals included", NEW),
                                         (134, "raw totals from published tables\n(Hardin), not recomputed", OLD)]):
        y = 0.66 - i * 0.2
        fig.patches.append(plt.Rectangle((0.08, y - 0.035), 0.5 * g * n / 504, 0.07, transform=fig.transFigure,
                                         color=col))
        text(fig, 0.1 + 0.5 * g * n / 504, y, f"  {round(n * g)} terms", size=15, weight="bold")
        text(fig, 0.08, y - 0.08, label, size=12, color=INK2, va="top")
    text(fig, 0.5, 0.16, "Reproducing the old terms shows the programs work;\nit doesn't prove the new ones on its own",
         size=13, color=INK2, ha="center", alpha=ease((s - 3.4) / 0.6))


def s_users(fig, s):
    title(fig, "Who can use this, honestly", y=0.88, size=20)
    bullets(fig, ["People testing formulas for\nlattice-point counts",
                  "Anyone checking their own programs\nagainst known values",
                  "Teachers: Burnside's lemma, hands-on"], s, start=0.4, step=1.1, y0=0.7, dy=0.15, size=14)
    text(fig, 0.5, 0.17, "Small, permanent reference data.\nThe math is classical; the computation is new.", size=13,
         color=INK2, ha="center", alpha=ease((s - 3.6) / 0.6))


def s_open(fig, s):
    title(fig, "The big open question, honestly", y=0.88, size=19)
    bullets(fig, ["How many dots fit on a huge n × n grid\nwith no three in a line? (Dudeney, 1900)",
                  "Never more than 2n, and 2n is reached\non grids as big as 78 × 78",
                  "Conjectured since 1968: huge grids fall\nshort of 2n, near 1.8n (Guy & Kelly)"], s, start=0.4,
            step=1.4, y0=0.7, dy=0.16, size=14)
    text(fig, 0.5, 0.17, "Still unsolved. Our counts don't settle it;\nthey add checked data around it.", size=13,
         color=INK2, ha="center", alpha=ease((s - 4.6) / 0.6))


def s_end(fig, s):
    text(fig, 0.5, 0.66, "All code, logs and data,\nwith a one-command check", size=19, weight="bold", ha="center",
         alpha=ease(s / 0.7))
    text(fig, 0.5, 0.47, "github.com/EigenOrbitLLC/research", size=18, weight="bold", color=NEW, ha="center",
         alpha=ease((s - 0.5) / 0.7))
    text(fig, 0.5, 0.38, "python evidence/verify_all.py", size=13, color=INK2, ha="center", alpha=ease((s - 0.9) / 0.7))
    text(fig, 0.5, 0.2, "Builds on OEIS work by R. H. Hardin, H. Ludwig, N. J. A. Sloane and D. Bevan",
         size=10.5, color=MUTED, ha="center", alpha=ease((s - 1.3) / 0.7))
    text(fig, 0.5, 0.15, "EigenOrbit Research  ·  AI-assisted, independently checked", size=11, color=MUTED,
         ha="center", alpha=ease((s - 1.3) / 0.7))


SCENES = [(3.0, s_title), (7.0, s_why), (7.0, s_puzzle), (4.4, s_symmetry), (8.0, s_square_example),
          (6.4, s_families), (8.6, s_gcd), (7.6, s_why_stopped), (7.6, s_how), (5.6, s_bars), (8.8, s_why500),
          (7.0, s_sure), (5.4, s_checks), (6.4, s_users), (7.6, s_open), (4.8, s_end)]


def main():
    fig = plt.figure(figsize=(SIZE_IN, SIZE_IN), dpi=DPI)
    w = h = int(SIZE_IN * DPI)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-r", str(FPS),
           "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-movflags", "+faststart", str(OUT)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    frames = 0
    for dur, draw in SCENES:
        n = int(round(dur * FPS))
        for i in range(n):
            fig.clear(); fig.patch.set_facecolor("white")
            s = i / FPS
            draw(fig, s)
            fade = min(1.0, s / 0.25, (dur - s) / 0.25)
            if fade < 1:
                fig.patches.append(plt.Rectangle((0, 0), 1, 1, transform=fig.transFigure, color="white",
                                                 alpha=1 - fade, zorder=100))
            fig.canvas.draw()
            proc.stdin.write(bytes(fig.canvas.buffer_rgba()))
            frames += 1
    proc.stdin.close(); proc.wait()
    print(OUT, frames, "frames", f"{frames / FPS:.1f} s", "exit", proc.returncode)


if __name__ == "__main__":
    main()
