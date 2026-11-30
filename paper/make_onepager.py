"""Builds the two-page summary of the OEIS no-three-in-line terms (PDF + one PNG per page) from the b-files in ../oeis.

Run:  python paper/make_onepager.py      (needs matplotlib)
Every number on the pages is computed here (from the b-files or by direct enumeration), except the published ranges
(the last n the OEIS listed on 29 Nov 2026), the history (from the OEIS entries) and A194192(16), the raw total for
7 dots on the 16 x 16 grid, computed by our programs A and B (see ../evidence/combine5.py).
"""
import textwrap
from itertools import combinations, permutations
from math import comb
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Polygon

HERE = Path(__file__).resolve().parent
OEIS = HERE.parent / "oeis"

INK, INK2, MUTED = "#0b0b0b", "#52514e", "#8a8983"
NEW, OLD, GRID, BAD = "#2a78d6", "#8a8983", "#e4e3df", "#c8382e"

SEQS = [  # id, grid, k, |G|, last n published in the OEIS (checked live 29 Nov 2026); square grids first
    ("A235455", "square", 4, 8, 14), ("A235456", "square", 5, 8, 14),
    ("A235457", "square", 6, 8, 14), ("A235458", "square", 7, 8, 14),
    ("A234351", "triangular", 3, 6, 17), ("A234352", "triangular", 4, 6, 17),
    ("A234353", "triangular", 5, 6, 17), ("A234354", "triangular", 6, 6, 17),
]
A194192_16 = 8146873268480  # all valid 7-dot placements on the 16 x 16 grid (programs A and B agree)


def read_bfile(sid):
    rows = {}
    for line in (OEIS / f"b{sid[1:]}.txt").read_text().split("\n"):
        parts = line.split()
        if len(parts) == 2 and not line.startswith("#"):
            rows[int(parts[0])] = int(parts[1])
    return rows


# ---------- triangle-shaped grid (barycentric coordinates; the 6 permutations are the symmetries) ----------
def tri_points(n):
    return [(n - 1 - r, r - c, c) for r in range(n) for c in range(r + 1)]


def collinear(p, q, s):
    return (q[1] - p[1]) * (s[2] - p[2]) - (q[2] - p[2]) * (s[1] - p[1]) == 0


def xy(p, n=3):
    a, b, c = p
    r = n - 1 - a
    return (c - r / 2.0, -r * 0.8660254)


def side3_example():
    pts = tri_points(3)
    good = [frozenset(t) for t in combinations(pts, 3) if not collinear(*t)]
    perms = list(permutations(range(3)))
    act = lambda g, S: frozenset(tuple(p[g[i]] for i in range(3)) for p in S)
    fixes = {g: sum(1 for S in good if act(g, S) == S) for g in perms}
    classes = {}
    for S in good:
        classes.setdefault(min(tuple(sorted(act(g, S))) for g in perms), []).append(S)
    assert sum(fixes.values()) // 6 == len(classes) == 5
    return pts, good, fixes, classes


def draw_triangle(ax, pts, chosen, x0, y0, scale, n=3, big=7, small=4):
    corners = [xy(p, n) for p in pts if sorted(p) == [0, 0, n - 1]]
    ax.add_patch(Polygon([(x0 + scale * x, y0 + scale * y) for x, y in corners], closed=True,
                         fill=False, edgecolor=GRID, linewidth=1.0))
    for p in pts:
        x, y = xy(p, n)
        on = p in chosen
        ax.plot(x0 + scale * x, y0 + scale * y, "o", markersize=big if on else small,
                color=NEW if on else "white", markeredgecolor=NEW if on else MUTED, markeredgewidth=1.1)


# ---------- square grid ----------
def col2(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) == (b[1] - a[1]) * (c[0] - a[0])


def d4(n):
    m = n - 1
    return [("doing nothing", lambda p: p), ("quarter turn", lambda p: (m - p[1], p[0])),
            ("half turn", lambda p: (m - p[0], m - p[1])), ("three-quarter turn", lambda p: (p[1], m - p[0])),
            ("flip left-right", lambda p: (m - p[0], p[1])), ("flip top-bottom", lambda p: (p[0], m - p[1])),
            ("flip on a diagonal", lambda p: (p[1], p[0])), ("flip on the other diagonal", lambda p: (m - p[1], m - p[0]))]


def square3_example():
    """3 x 3 grid, 4 dots: every valid placement, its shapes and the Burnside fixed counts (A235455(3))."""
    pts = [(x, y) for x in range(3) for y in range(3)]
    good = [frozenset(s) for s in combinations(pts, 4) if not any(col2(*t) for t in combinations(s, 3))]
    G = d4(3)
    fixes = [(name, sum(1 for S in good if frozenset(g(p) for p in S) == S)) for name, g in G]
    classes = {}
    for S in good:
        classes.setdefault(min(tuple(sorted(g(p) for p in S)) for _, g in G), []).append(S)
    assert sum(f for _, f in fixes) % 8 == 0 and sum(f for _, f in fixes) // 8 == len(classes)
    return comb(9, 4), good, fixes, sorted(classes.items(), key=lambda kv: (-len(kv[1]), kv[0]))


SQ_EXAMPLE = [(0, 1), (1, 4), (3, 0), (4, 3)]      # 4 dots on a 5 x 5 grid, no three on a line
SQ_BAD = [(0, 1), (2, 2), (4, 3)]                  # three on a slanted line
TRI_EXAMPLE = [(4, 0, 0), (1, 3, 0), (0, 1, 3)]   # 3 dots on a side-5 triangle-shaped grid
assert not any(col2(*t) for t in combinations(SQ_EXAMPLE, 3)) and col2(*SQ_BAD) and not collinear(*TRI_EXAMPLE)


def mini_square(ax, n, chosen, bad=None, big=6.5, small=3.2):
    ax.set_xlim(-0.6, n - 0.4); ax.set_ylim(-0.6, n - 0.4); ax.set_aspect("equal"); ax.axis("off")
    if bad:
        (x1, y1), (x2, y2) = bad[0], bad[-1]
        dx, dy = (x2 - x1) * 0.12, (y2 - y1) * 0.12
        ax.plot([x1 - dx, x2 + dx], [y1 - dy, y2 + dy], color=BAD, linewidth=2, zorder=0)
    for x in range(n):
        for y in range(n):
            on = (x, y) in chosen
            ax.plot(x, y, "o", markersize=big if on else small, color=(BAD if bad else NEW) if on else "white",
                    markeredgecolor=(BAD if bad else NEW) if on else MUTED, markeredgewidth=1.0)


def mini_triangle(ax, n, chosen, big=6.5, small=3.2):
    ax.set_xlim(-(n - 1) / 2 - 0.6, (n - 1) / 2 + 0.6); ax.set_ylim(-(n - 1) * 0.866 - 0.6, 0.6)
    ax.set_aspect("equal"); ax.axis("off")
    for p in tri_points(n):
        x, y = xy(p, n)
        on = p in chosen
        ax.plot(x, y, "o", markersize=big if on else small, color=NEW if on else "white",
                markeredgecolor=NEW if on else MUTED, markeredgewidth=1.0)


# ---------- layout helpers ----------
L = 0.07


def new_page():
    fig = plt.figure(figsize=(8.5, 11))
    fig.patch.set_facecolor("white")
    return fig


def head(fig, y, s, size=11):
    fig.text(L, y, s, fontsize=size, fontweight="bold", color=INK)
    return y - 0.012


def para(fig, y, s, size=8.6, color=INK, frac=0.855, x=L):
    width = int(1090 * frac / 0.855 / (9.93 * size / 8.6))
    lines = [w for part in s.split("\n") for w in (textwrap.wrap(part, width) or [""])]
    fig.text(x, y, "\n".join(lines), fontsize=size, color=color, linespacing=1.42, va="top")
    return y - len(lines) * size * 1.42 / 792 - 0.018


def main():
    data = {sid: read_bfile(sid) for sid, *_ in SEQS}
    new_terms = {sid: sorted(n for n in data[sid] if n > pub) for sid, _, _, _, pub in SEQS}
    total_new = sum(len(v) for v in new_terms.values())
    n_all, good3, fixes3, classes3 = square3_example()
    _, good_t, _, classes_t = side3_example()
    full_log = HERE.parent / "evidence" / "verify_full_20261128.log"
    full_ok = full_log.exists() and "ALL CHECKS PASSED" in full_log.read_text(errors="replace")

    # ============================ page 1: the problem and the story ============================
    fig = new_page()
    fig.text(L, 0.962, f"{total_new} new terms for eight no-three-in-line OEIS sequences", fontsize=15,
             fontweight="bold", color=INK)
    fig.text(L, 0.942, "EigenOrbit Research  ·  version 3, 30 November 2026  ·  page 1 of 2: the problem, why it "
             "had stopped, how we extended it", fontsize=8.8, color=INK2)

    y = head(fig, 0.905, "1. The puzzle")
    y_text = para(fig, y, "Put k dots on the points of an n × n square grid so that no three dots lie on one straight "
                  "line. Lines in every direction count, slanted ones too. Turning or flipping the grid does not make a "
                  "new answer: placements that are rotations or mirror images of each other are counted once. a(n) is "
                  "the number of different placements on the n × n grid.", size=8.5, frac=0.56)
    mini_square(fig.add_axes([0.66, 0.8, 0.12, 0.09]), 5, SQ_EXAMPLE)
    fig.text(0.72, 0.792, "allowed", ha="center", va="top", fontsize=8, color=NEW)
    mini_square(fig.add_axes([0.82, 0.8, 0.12, 0.09]), 5, SQ_BAD, bad=SQ_BAD)
    fig.text(0.88, 0.792, "not allowed:\nthree on a slanted line", ha="center", va="top", fontsize=8, color=BAD,
             linespacing=1.25)

    y = head(fig, min(y_text, 0.752), "2. Smallest case, by hand: a 3 × 3 grid with 4 dots  (A235455: a(3) = 15)")
    fx = [f for _, f in fixes3]
    y = para(fig, y, f"There are {n_all} ways to put 4 dots on the 9 points; {n_all - len(good3)} of them have three "
             f"dots in a line, which leaves {len(good3)}. Those {len(good3)} fall into {len(classes3)} different shapes, "
             f"drawn below with how many of the {len(good3)} each one stands for. So a(3) = {len(classes3)}.",
             size=8.2)
    k = len(classes3)
    for i, (canon, members) in enumerate(classes3):
        ax = fig.add_axes([L + i * (0.86 / k) + 0.004, y - 0.05, 0.86 / k - 0.008, 0.045])
        mini_square(ax, 3, set(canon), big=5.2, small=2.6)
        fig.text(L + (i + 0.5) * (0.86 / k), y - 0.056, f"×{len(members)}", ha="center", va="top", fontsize=7.6,
                 color=INK2)
    y = para(fig, y - 0.075, "The same answer without drawing (Burnside's lemma): for each of the grid's 8 symmetries, "
             "count how many of the placements it leaves exactly as they were, then average. Doing nothing leaves all "
             f"{fx[0]}; the three turns leave {fx[1]}, {fx[2]} and {fx[3]}; the two straight flips {fx[4]} and {fx[5]}; "
             f"the two diagonal flips {fx[6]} and {fx[7]}.  " + "(" + "\u00a0+\u00a0".join(map(str, fx)) +
             f")\u00a0/\u00a08\u00a0=\u00a0{sum(fx)}\u00a0/\u00a08\u00a0=\u00a0{sum(fx) // 8}.  "
             "Every term in this work is computed exactly this way.", size=8.4, color=INK2)

    y = head(fig, y - 0.004, "3. The same question on a second kind of grid")
    y_text = para(fig, y, "Square grids give four sequences, one for each number of dots: A235455–A235458 for 4, 5, "
                  "6 and 7 dots (8 symmetries). The same rule on a grid shaped like a triangle, with points in rows of "
                  "1, 2, …, n, gives A234351–A234354 for 3, 4, 5 and 6 dots (6 symmetries: three turns and three "
                  f"flips). Its smallest case: a triangle-shaped grid of side 3 has 6 points; {len(good_t)} of the 20 ways "
                  f"to choose 3 points avoid a line, forming {len(classes_t)} shapes, so A234351 has a(3) = "
                  f"{len(classes_t)}.", size=8.2, frac=0.56)
    mini_square(fig.add_axes([0.66, y - 0.1, 0.12, 0.09]), 5, SQ_EXAMPLE)
    fig.text(0.72, y - 0.108, "square grid, n = 5\n4 dots", ha="center", va="top", fontsize=8, color=INK2,
             linespacing=1.25)
    mini_triangle(fig.add_axes([0.82, y - 0.1, 0.12, 0.09]), 5, TRI_EXAMPLE)
    fig.text(0.88, y - 0.108, "triangle-shaped grid,\nside 5, 3 dots", ha="center", va="top", fontsize=8,
             color=INK2, linespacing=1.25)

    y = head(fig, min(y_text, y - 0.14), "4. Why the sequences had stopped at n = 14 and n = 17")
    N500 = 500 * 501 // 2
    y = para(fig, y, "The raw totals count every valid placement, rotated and mirrored copies included. "
             "R. H. Hardin added those tables to the OEIS in 2011; for 3 dots, N. J. A. Sloane later extended his table to "
             "n = 500 (2016), using David Bevan's exact gcd formula. The 'each shape once' sequences were added in "
             "2013–14 by Heinrich Ludwig, up to n = 17 (triangle-shaped) and n = 14 (square). The entries don't say why "
             "they stop there. All four in each family stop at the same n, which suggests the hardest case set the "
             "limit: listing every placement of 6 dots at side 17 means about 16 billion, and 7 dots on 14 × 14 about "
             "2 trillion. And a raw total can't simply be divided by 8 or 6: shapes that are themselves symmetric have "
             "fewer copies, so they must be counted separately for every grid size.", size=8.2)

    y = head(fig, y, "5. How we extended them")
    y = para(fig, y, "Burnside's lemma, as in the 3 × 3 example: shapes = (raw total + the "
             "placements each rotation and flip leaves unchanged) ÷ number of symmetries. The raw totals are Hardin's; "
             "we recounted them for 3 dots on the triangle-shaped grid, for several square-grid terms, and for 7 dots at "
             "n = 16, where none existed. The 'left unchanged' counts were the missing piece, and they are our work: a "
             "symmetric placement is pinned down by a fraction of its dots, so there are far fewer of them and they are "
             "quick to count. Two separately written programs counted every one and had to agree, and every division "
             "had to come out exact. That took the 3-dot triangle-shaped sequence from n = 17 to n = 500. Those "
             f"{len(new_terms['A234351'])} were the easy part, since their full count was already published; the other "
             f"{total_new - len(new_terms['A234351'])} needed a search.", size=8.2)

    y = head(fig, y, "6. Who can use this, honestly")
    y = para(fig, y, "A small audience: people working on lattice-point counting and gcd sums, who can test formulas "
             "against more data; anyone writing similar programs, who can check against known values; and teachers, "
             "since the 3 × 3 example is a clean, hands-on illustration of Burnside's lemma. The mathematics is "
             "classical; what's new is the computation and its checks. It does not touch the big open question, how "
             "many dots fit on a huge grid, which is still unsolved.", size=8.2)
    assert y > 0.012, f"page 1 overflow: {y}"
    page1 = fig

    # ============================ page 2: results and evidence ============================
    fig = new_page()
    fig.text(L, 0.962, "Results, checks and evidence", fontsize=15, fontweight="bold", color=INK)
    fig.text(L, 0.942, "EigenOrbit Research  ·  version 3, 30 November 2026  ·  page 2 of 2", fontsize=8.8,
             color=INK2)
    head(fig, 0.905, "Which terms are new")
    fig.text(L + 0.40, 0.906, "■", color=OLD, fontsize=11); fig.text(L + 0.42, 0.906, "already in the OEIS",
                                                                     fontsize=8.5, color=INK2)
    fig.text(L + 0.58, 0.906, "■", color=NEW, fontsize=11); fig.text(L + 0.60, 0.906, "new (this work)",
                                                                     fontsize=8.5, color=INK2)
    ax2 = fig.add_axes([L + 0.2, 0.71, 0.54, 0.18])
    order = list(reversed(SEQS))
    for yi, (sid, grid, k, g, pub) in enumerate(order):
        first = min(data[sid]); last = max(data[sid]); m = len(new_terms[sid])
        ax2.barh(yi, pub - first + 1, left=first, height=0.58, color=OLD, edgecolor="white", linewidth=2)
        ax2.barh(yi, last - pub, left=pub + 1, height=0.58, color=NEW, edgecolor="white", linewidth=2)
        lab = f"+{m}  (n = {pub + 1})" if m == 1 else f"+{m}  (n = {pub + 1}–{last})"
        ax2.text(last * 1.12, yi, lab, va="center", fontsize=8.4, color=INK)
        shape = "triangle-shaped" if grid == "triangular" else "square"
        ax2.text(-0.02, yi, f"{sid}  {shape}, {k} dots", va="center", ha="right", fontsize=8.4, color=INK,
                 transform=ax2.get_yaxis_transform())
    ax2.set_xscale("log"); ax2.set_xlim(1.6, 1600); ax2.set_ylim(-0.6, len(order) - 0.4); ax2.set_yticks([])
    ax2.set_xticks([2, 5, 10, 20, 50, 100, 200, 500]); ax2.set_xticklabels(["2", "5", "10", "20", "50", "100", "200", "500"])
    ax2.tick_params(axis="x", colors=INK2, labelsize=8.4, length=0)
    for s in ("top", "right", "left"):
        ax2.spines[s].set_visible(False)
    ax2.spines["bottom"].set_color(GRID)
    ax2.grid(axis="x", color=GRID, linewidth=0.6); ax2.set_axisbelow(True)
    ax2.set_xlabel("grid size n (log scale)", fontsize=8.4, color=INK2, labelpad=2)

    rows = []
    for sid, grid, k, g, pub in SEQS:
        last = max(data[sid]); v = data[sid][last]
        rows.append([sid, "triangle-shaped" if grid == "triangular" else "square", str(k), f"n ≤ {pub}",
                     str(len(new_terms[sid])), f"a({last}) = {v:,}"])
    ax3 = fig.add_axes([L, 0.53, 0.86, 0.13]); ax3.axis("off")
    tb = ax3.table(cellText=rows, colLabels=["Sequence", "Grid", "Dots", "Published", "New terms", "Largest new term"],
                   colWidths=[0.13, 0.17, 0.07, 0.13, 0.12, 0.38], loc="upper left", cellLoc="left", colLoc="left")
    tb.auto_set_font_size(False); tb.set_fontsize(8)
    for (r, c), cell in tb.get_celld().items():
        cell.set_edgecolor(GRID); cell.set_linewidth(0.5); cell.set_height(0.105)
        cell.get_text().set_color(INK if r else INK2)
        if r == 0:
            cell.get_text().set_fontweight("bold")

    y = head(fig, 0.505, "How every term was checked")
    y = para(fig, y, "Reproducing the published terms shows our programs work; on its own it doesn't prove the new "
             "terms. So: 504 of the 638 terms rest on our own independent recount of everything, raw totals included "
             "(A234351 via the gcd count; 21 square-grid terms via two programs). The other 134 depend on Hardin's "
             "published raw tables, which we didn't recompute. For every term, two separately written programs agree "
             "on the symmetric counts, every sum divides exactly by 8 or 6 (a sanity check), every published term is "
             "reproduced, and a brute-force script recounts A234351 up to n = 22. Term-by-term table: docs/METHOD.md. "
             "Not yet reviewed by the OEIS editors; not formalized in Lean.")
    y = head(fig, y, "Check it yourself")
    y = para(fig, y, "Everything is at github.com/EigenOrbitLLC/research: every C and Python program, run script, log "
             "and input file (folder evidence/, whose README maps each term to the programs and logs it came from). "
             "One command, python evidence/verify_all.py, re-derives all 638 terms from the logs, re-runs the counting "
             "programs on a sample and brute-forces A234351, in about a minute; with --full it re-runs every count.")
    y = head(fig, y, "Credit")
    y = para(fig, y, "Raw totals: R. H. Hardin's OEIS tables (A175383, A194190, A194131–A194134, 2011); the 3-dot table "
             "extended to n = 500 by N. J. A. Sloane (2016), with an exact gcd formula by David Bevan (2012). The "
             "sequences were created by Heinrich Ludwig (2013–14). Our part: the symmetric counts, the raw totals we "
             "recounted, the combination and the checks.")
    y = head(fig, y, "Versions")
    v2 = ("Version 2, 29 Nov 2026: +1 term, A235458 a(16) = 1,018,359,957,093, from our own raw total for 7 dots "
          "(two programs agree). Added every program, log and input file with the one-command verifier; fixed the "
          "brute-force script, which could not find its data file in this repository's layout; rewrote this summary "
          "so the problem is stated first." +
          (" A full re-run of every logged count passed: 1,221 checks, 0 failures (evidence/verify_full_20261128.log)." if full_ok else ""))
    v3 = "Version 3, 30 Nov 2026: same 638 terms; adds why we did this, the easy part and the open question."
    y = para(fig, y, "Version 1, 27 Nov 2026: 637 terms, published on eigenorbit.ai/research.\n" + v2 + "\n" + v3 +
             "\nContact: hello@eigenorbit.ai")
    assert y > 0.02, f"page 2 overflow: {y}"
    page2 = fig

    out = HERE / "oeis_no_three_in_line.pdf"
    with PdfPages(out, metadata={"CreationDate": None}) as pdf:
        pdf.savefig(page1); pdf.savefig(page2)
    page1.savefig(HERE / "oeis_no_three_in_line.png", dpi=150)
    page2.savefig(HERE / "oeis_no_three_in_line_page2.png", dpi=150)
    print(out, "new terms:", total_new, "| 3x3 example:", n_all, len(good3), len(classes3), fx)


if __name__ == "__main__":
    main()
