# EigenOrbit Research

Results from EigenOrbit LLC's research pipeline, with everything needed to check them yourself.
Our work is AI-assisted. Nothing is listed here until a check that could have failed has passed.
Each section says exactly which checks were run, and which weren't.

## The problem
Put k dots on the points of an **n × n square grid** so that **no three dots lie on one straight line** (in any
direction, slanted lines too). Placements that are rotations or mirror images of each other count once. a(n) is the
number of different placements on the n × n grid.

*Smallest case, by hand:* on a 3 × 3 grid there are 126 ways to place 4 dots; 78 of them have no three in a line, and
they form 15 different shapes, so A235455 has a(3) = 15.

The same rule on a **triangle-shaped grid** (points in rows of 1, 2, …, n) gives the second family. These are the OEIS's own definitions:
- A235455–A235458: "Number of non-equivalent (mod D_4) ways to arrange k points on an n X n square grid so that no
  three points are collinear", for k = 4, 5, 6, 7.
- A234351–A234354: "Number of non-equivalent (mod D_3) ways to arrange k indistinguishable points on a triangular grid
  of side n so that no three points are collinear", for k = 3, 4, 5, 6.

Only square grids are covered, not general rectangles.

## Why they had stopped, and how we extended them
- **Two kinds of count.** The raw total counts every valid placement, rotated and mirrored copies included.
  R. H. Hardin added those tables to the OEIS in 2011, and they go much further, for example to n = 78 for 4 dots on
  the triangle-shaped grid. The "each shape once" sequences were added in 2013–14 by Heinrich Ludwig, up to n = 17
  (triangle-shaped) and n = 14 (square), and nobody had extended them since.
- **Why it isn't just division.** You can't divide a raw total by 8 or 6, because shapes that are themselves
  symmetric have fewer copies. Burnside's lemma fixes this:
  shapes = (raw total + the placements each rotation and flip leaves unchanged) ÷ number of symmetries.
- **What we did.** The "left unchanged" counts were the missing piece. Symmetric placements are pinned down by a
  fraction of their dots, so they are rare and quick to count. We counted every one with two separately written
  programs that had to agree, and then every division had to come out exact. We recounted some raw totals ourselves,
  and computed a new one: 8,146,873,268,480 placements of 7 dots on the 16 × 16 grid.
- **Why it matters.** The OEIS is where mathematicians look up and test number patterns; longer, checked data lets
  people test formulas for these counts and catch mistakes. The no-three-in-line question (Dudeney, 1917) is still
  open for large grids. And every term here can be re-checked by anyone with one command.

## Results
| Folder | Result | How it is checked | Lean |
|---|---|---|---|
| [`oeis/`](oeis/) | 638 new terms for 8 OEIS no-three-in-line sequences (A234351–A234354, A235455–A235458) | Two independently written programs agree on every symmetry-fixed count; every published term is reproduced; every Burnside sum divides exactly; a separate brute-force script re-checks A234351 up to n = 22 | not formalized |

Two-page summary with figures: [paper/oeis_no_three_in_line.pdf](paper/oeis_no_three_in_line.pdf) (made by `paper/make_onepager.py` from the b-files).

## OEIS terms: credit and scope
For most terms the labeled (raw) counts come from R. H. Hardin's OEIS tables (A175383, A194190, A194131–A194134).
Our part is the symmetry-fixed counts (two independent programs), the Burnside combination and the checks.
For k = 3 on the triangular grid, and for the square-grid k = 7 count behind A235458 a(16), we recounted the labeled counts independently (two programs). The terms are not yet reviewed
by the OEIS editors. This is reference data related to Dudeney's no-three-in-line puzzle; it doesn't solve that puzzle.

Everything behind the terms is in [`evidence/`](evidence/): every program (C and Python), run script, log and input file.
[`evidence/README.md`](evidence/README.md) maps each term to the programs and logs it came from.

Check it yourself (Python 3 only):

    python evidence/verify_all.py

This re-derives all 638 new terms from the logs, re-runs the counting programs on a sample, and brute-forces A234351;
`--full` re-runs every logged count. The brute force on its own (under a minute):

    python oeis/check_A234351.py 20

## Versions
- **Version 1, 27 Nov 2026:** 637 new terms, published on eigenorbit.ai/research.
- **Version 2, 29 Nov 2026:**
  - One more term, A235458 a(16) = 1,018,359,957,093. Here the "all placements" count is our own: two separately
    written programs agree on it, and both match Hardin's table at n = 15. See `evidence/combine5.py`.
  - Added [`evidence/`](evidence/): every program, run script, log and input file behind the terms, and
    `evidence/verify_all.py`, which re-derives all 638 terms with one command.
  - Fixed `oeis/check_A234351.py`: it couldn't find its data file in this repository's layout, and it now fails
    loudly on any mismatch.
  - Added a two-page summary and a 68-second explainer video, [`paper/oeis_explainer.mp4`](paper/oeis_explainer.mp4).
    Both are generated by scripts in `paper/` from the b-files.
- **Full re-run, 29 Nov 2026:** `python evidence/verify_all.py --full` re-ran every logged count from scratch: 1,221 checks, 0 failures, 0 skipped (about 2 h 50 min). The log is [`evidence/verify_full_20261128.log`](evidence/verify_full_20261128.log).
- Checked against the live OEIS on 29 Nov 2026: all eight sequences still end at n = 17 (triangular) and n = 14
  (square), with no edits since 2016, and our values don't appear anywhere in the OEIS.

## Contact
hello@eigenorbit.ai
