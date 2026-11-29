# Extending eight no-three-in-line sequences: method, checks and references

EigenOrbit Research, November 2026. This is the full write-up behind [`../README.md`](../README.md).

## 1. The problem

**Square grids.** Take the n² points of an n × n square grid. Choose k of them so that no three of the chosen points
lie on one straight line, in any direction (horizontal, vertical, diagonal or any other slope). Two choices are the same
if a symmetry of the square turns one into the other. The square has 8 symmetries (the dihedral group D₄): doing
nothing, three turns (a quarter, a half and three quarters) and four flips (left to right, top to bottom, and the two
diagonals). The OEIS defines:

- A235455, A235456, A235457, A235458: "Number of non-equivalent (mod D_4) ways to arrange k points on an n X n square
  grid so that no three points are collinear", for k = 4, 5, 6 and 7.

**Triangle-shaped grids.** Take a triangular arrangement of side n, with points in rows of 1, 2, …, n, so n(n+1)/2
points in all. Its 6 symmetries (the dihedral group D₃) are doing nothing, two turns (a third and two thirds) and three
flips, one through each corner. The OEIS defines:

- A234351, A234352, A234353, A234354: "Number of non-equivalent (mod D_3) ways to arrange k indistinguishable points
  on a triangular grid of side n so that no three points are collinear", for k = 3, 4, 5 and 6.

With k = 3, the condition simply says the three points form a real triangle. So A234351 counts the different
triangles whose corners are points of the grid. Only square grids are covered, not general rectangles.

## 2. Background

- **Where the question comes from.** Henry Dudeney first posed the no-three-in-line problem in 1900, as a puzzle in
  *The Weekly Dispatch*: place 16 pawns on a chessboard with no three in a line. He returned to it in a later book
  version (1917).
- **The classical question is the maximum.** At most 2n points fit on an n × n grid. By 2026, arrangements with 2n
  points were known for every n up to 70. Guy and Kelly (1968) conjectured that for large n the true maximum falls
  well below 2n. That remains open.
- **Counting is a different question.** Instead of the largest arrangement, these sequences count all small
  arrangements of a fixed size k, up to symmetry. That's enumerative reference data. It helps people test formulas and
  growth estimates, but it doesn't bear on the 2n question. Related OEIS sequences count the maximal 2n-point
  solutions: [A000755](https://oeis.org/A000755), and up to symmetry [A000769](https://oeis.org/A000769).
- **The existing data.** R. H. Hardin contributed tables of the raw totals in 2011, where every valid placement counts
  and rotated or mirrored copies count separately. They are [A175383](https://oeis.org/A175383) (square grid, k = 4),
  [A194190](https://oeis.org/A194190) (square, k = 5), A194191 and A194192 (square, k = 6 and 7), and
  [A194131](https://oeis.org/A194131)–[A194134](https://oeis.org/A194134) (triangle-shaped, k = 3–6). These tables go
  much further than the symmetry-reduced sequences, for example to n = 78 for k = 4 on the triangle-shaped grid.
  Heinrich Ludwig added the symmetry-reduced sequences in 2013–14, up to n = 14 (square) and n = 17 (triangle-shaped).
  Their OEIS histories show no extensions since 2016.

## 3. Method: Burnside's lemma

Let G be the symmetry group (|G| = 8 or 6) acting on the set X of valid placements. Burnside's lemma, also called the
Cauchy–Frobenius lemma or the orbit-counting theorem, says the number of distinct placements up to symmetry is the
average number of placements each symmetry leaves unchanged:

    a(n) = (1/|G|) · Σ_{g ∈ G} |Fix(g)|

- **Doing nothing** fixes every placement, so its term is the raw total: Hardin's table, or our own recount.
- **Every other symmetry g** fixes only the placements that are unions of whole g-orbits of grid points. Such a
  placement is pinned down by a fraction of its points, so these counts are far smaller and quicker to compute than the
  raw total. They were the missing piece, and computing them is our work.

**Worked example (A235455, a(3) = 15).** On a 3 × 3 grid there are C(9, 4) = 126 ways to choose 4 points. Of those,
48 contain three points on a line, which leaves 78 valid placements. Here's how many of the 78 each symmetry leaves
unchanged:

| Symmetry | Placements left unchanged |
|---|---|
| doing nothing | 78 |
| quarter turn | 2 |
| half turn | 6 |
| three-quarter turn | 2 |
| flip left to right | 6 |
| flip top to bottom | 6 |
| flip on one diagonal | 10 |
| flip on the other diagonal | 10 |

The total is 120, and 120 / 8 = 15, which matches the 15 shapes drawn in the summary PDF.
`paper/make_onepager.py` recomputes this table by direct enumeration.

**The triangle-shaped grid** works the same way with |G| = 6. On the side-3 grid, 17 of the 20 ways to choose 3 points
avoid a line. The fixed counts are 17 (doing nothing), 2 and 2 (the two turns), and 3, 3 and 3 (the three flips). That
gives 30 / 6 = 5 = A234351(3).

## 4. The programs

Each fixed count in the sums comes from two separately written programs that use different methods:

| Program | Grid | Counts | Method |
|---|---|---|---|
| `nta.c` (A) | square | raw total and fixed counts | line-mask bitset backtracking (OpenMP) |
| `ntb.c` (B) | square | the same, written independently | gcd line walking (no cross products), points taken in decreasing order; fixed counts by orbit-forced recursion |
| `ntfix.c` | square | fixed counts only (n ≤ 64) | generated from `ntb.c` by `mkfix.py` |
| `fixpy.py` (C) | square | fixed counts | Python, exact integers, cross-product collinearity |
| `tri.c` (T) | triangle-shaped | fixed counts | C, gcd line walking with orbit-forced backtracking (adapted from `ntfix.c`) |
| `trifix.py` (P) | triangle-shaped | fixed counts | Python, barycentric coordinates, cross products |
| `tri3fix.py` (Q) | triangle-shaped, k = 3 | fixed counts | from the geometry of the orbits, independent of P and T |
| `tri3lab.py` | triangle-shaped, k = 3 | raw total | C(N, 3) minus collinear triples, counted in closed form with gcd sums |
| `oeis/check_A234351.py` | triangle-shaped, k = 3 | a(n) itself | brute force: every triple, reduced to a canonical form |

Five scripts, `evidence/combine.py` to `combine5.py`, assemble the terms. Each one stops with an error unless all of
these hold:
1. the two programs' fixed counts agree;
2. every Burnside sum divides exactly by |G|;
3. every term the OEIS already lists is reproduced;
4. for k = 3 on the triangle-shaped grid, our raw totals equal Hardin's;
5. for 7 dots at n = 16, programs A and B agree on the raw total, and both match Hardin's table at n = 15.

## 5. How strong the checks are

- **Independent agreement is the main check.** Two programs built on different representations and algorithms would
  have to make the same mistake to agree on a wrong number.
- **Exact divisibility is a sanity check, not a proof.** A wrong count still divides exactly by chance about one time
  in |G|. It catches most errors, and it's cheap.
- **Reproducing all published terms** calibrates every program against independent historical data.
- **Brute force** for A234351 up to n = 22 never uses Burnside's lemma at all.
- **A full re-run** (`python evidence/verify_all.py --full`) recomputes every logged Python count from scratch:
  1,221 checks, 0 failures ([`../evidence/verify_full_20261128.log`](../evidence/verify_full_20261128.log)).

## 6. Limits

- **Most raw totals are Hardin's.** Where we didn't recount them, the terms inherit his tables. A mistake there would
  carry through. Our checks only partly cover that case: an error would usually break exact divisibility, but not
  always.
- **No outside review yet.** The terms haven't been reviewed by the OEIS editors, and nothing here is a formal proof.
- **The newest terms took the most compute.** The C programs run in parallel and are best rebuilt and run on Linux
  (see [`../evidence/README.md`](../evidence/README.md)). The Python programs alone reproduce every logged fixed count.

## 7. Reproducing from scratch
- **Quick check (about a minute):** `python evidence/verify_all.py` re-derives all 638 terms from the logs, re-runs
  the counting programs on a sample, and brute-forces A234351 up to n = 16.
- **Full check (hours):** `python evidence/verify_all.py --full` re-runs every logged Python count, and the brute force
  up to n = 22.
- **The C programs:** build them with `gcc -O2 -fopenmp`; the `evidence/run*.sh` scripts show the exact runs.

## References
- H. E. Dudeney, puzzle in *The Weekly Dispatch*, 29 April and 13 May 1900. A later version appears in
  *Amusements in Mathematics* (1917).
- R. K. Guy and P. A. Kelly, "The no-three-in-line problem", *Canadian Mathematical Bulletin* 11 (1968), 527–531.
- W. Burnside, *Theory of Groups of Finite Order* (1897). The lemma was known earlier to Cauchy (1845) and Frobenius
  (1887).
- OEIS sequences A234351–A234354, A235455–A235458 (H. Ludwig, 2013–14); A175383, A194131–A194134, A194190–A194192
  (raw totals; tables by R. H. Hardin, 2011); A000755 and A000769 (maximal solutions). The On-Line Encyclopedia of
  Integer Sequences, https://oeis.org.
- "No-three-in-line problem", Wikipedia, read 29 November 2026, for the history and the 2026 state of the 2n question.
