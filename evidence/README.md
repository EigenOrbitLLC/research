# Evidence for the 638 OEIS terms

This folder is the complete working set behind `../oeis/`: every program, run script, log, intermediate table
and input file we used, exactly as produced. The changes are listed under "What was changed or left out" below.

**One command checks everything** (Python 3 only, about a minute):

    python evidence/verify_all.py          # from the repository root
    python evidence/verify_all.py --full   # also re-runs every logged Python count (hours)

The full run was done on 29 Nov 2026: 1,221 checks, 0 failures, 0 skipped. Its output is `verify_full_20261128.log`.

## How each term is made
Every term is a Burnside average over the grid's symmetry group G (|G| = 8 for the square grid, 6 for the triangle):

    a(n) = ( labeled(n) + sum of the counts left unchanged by each non-identity symmetry ) / |G|

`labeled(n)` counts all placements before symmetry. For most terms it comes from R. H. Hardin's OEIS tables;
we recounted it ourselves where the table below says so. The symmetry-fixed counts are ours, each produced by two
independently written programs that must agree.

| Terms | Combined by | Labeled counts from | Fixed counts: program 1 = program 2 |
|---|---|---|---|
| A235455 a(15..22), A235456 a(15..22), A235457 a(15..20), A235458 a(15) | `combine.py` | Hardin A175383, A194190, A194191, A194192 (values typed into `combine.py`); recounted for A235455/6 n ≤ 22 and A235457 n ≤ 17 by programs A and B (`outA_k45.log`, `outB_k45.log`, `outA_k6.log`, `outB_k6.log`) | `outB_fix.log` (ntb.c) = `outC.log` (fixpy.py) |
| A235455 a(23..55), A235456 a(23..24) | `combine2.py` | `bfiles/b175383.txt`, `bfiles/b194190.txt` | `outB_fix2.log` (ntfix.c) = `outC2.log` (fixpy.py) |
| A234351 a(18..300), A234352 a(18..78), A234353 a(18..42), A234354 a(18..27) | `combine3.py` | `bfiles/b194131.txt` to `b194134.txt`; for k = 3 also recounted (`lab3.txt`, tri3lab.py) | `outT.log` (tri.c) = `outP.log` (trifix.py) |
| A234351 a(301..500) | `combine4.py` | `bfiles/b194131.txt` = our recount `lab3.txt` | `outP3.log` (trifix.py) = `outQ3.log` (tri3fix.py); calibration `outQ.log` = `outT.log` = `outP.log` for n ≤ 300 |
| A235458 a(16) | `combine5.py` | **our own count**, by programs A and B, which agree (`outA_k7.log`, `outB_k7.log`) and match Hardin at n = 15 | program B = fixpy.py (`outC.log`, n = 16) |

Each combine script stops with an error unless the two programs agree, every sum divides exactly by |G|, and every
term already in the OEIS is reproduced. Output: `terms.txt`, `terms2.txt` (identical), `terms3.txt`, `terms4.txt`,
and combine5's printout for A235458 a(16).

## The programs
| Program | Language | What it counts | Method |
|---|---|---|---|
| `nta.c` (A) | C, OpenMP | square grid: labeled count + D4 fixed counts | backtracking over placements |
| `ntb.c` (B) | C, OpenMP | the same, written separately | different search order; D4 as transpose + quarter turns |
| `ntfix.c` | C | square grid: fixed counts only, n ≤ 64 | generated from ntb.c by `mkfix.py` (same logic) |
| `fixpy.py` (C) | Python | square grid: D4 fixed counts | exact integers, cross products |
| `tri.c` (T) | C | triangular grid: D3 fixed counts | gcd line walking |
| `trifix.py` (P) | Python | triangular grid: D3 fixed counts | barycentric coordinates, cross products |
| `tri3fix.py` (Q) | Python | triangular grid, k = 3: D3 fixed counts | orbit geometry, independent of P and T |
| `tri3lab.py` | Python | triangular grid, k = 3: labeled count | C(N,3) minus collinear triples, gcd closed form |
| `../oeis/check_A234351.py` | Python | A234351 directly | brute force over all triples, canonical forms |

Build the C programs on Linux or WSL with `gcc -O2 -fopenmp -o nta nta.c` (and the same for `ntb`, `ntfix`, `tri`).
Run scripts: `runA.sh`, `runK7.sh`, `runT.sh`, `runT2.sh`, `runT3.sh` (bash), `runP.py`, `runP3.py` (Python on Windows).

## Inputs from elsewhere
`bfiles/` holds copies of OEIS b-files, downloaded 25–26 Nov 2026: A175383, A194190 and A194131–A194134 are
R. H. Hardin's labeled counts, which we build on and credit. `b194136.txt` was downloaded but isn't used by any script.
OEIS content is available under CC BY-SA 4.0.

## What was changed or left out
- **Changed:** in the five `run*.sh` scripts, the `cd` line, which named a folder on our computer, now reads
  `cd "$(dirname "$0")"`. In `runP.py` and `runP3.py`, the one-line descriptions no longer mention our setup, and the process
  priority flags now apply only on Windows, so the scripts run anywhere.
- **Left out:** the compiled Linux binaries (`nta`, `ntb`, `ntaf`, `ntbf`, `ntfix`, `tri`; build them from the sources),
  `__pycache__`, and four empty files (`lab3.err`, `runP.err`, `runP3.err`, `outT3.log`).
- **Kept as is, though not used:** `outB_fix.log` also records two crashes of an early build, `ntbf`, which was
  replaced. Every fixed count `combine.py` uses is cross-checked against the Python program. `outP3.partial` and `outT.unsorted` are the raw,
  unsorted forms of `outP3.log` and `outT.log`.

## What this does not show
- The labeled counts for most terms are Hardin's, not ours. We recounted them only where the table says.
- The terms have not yet been reviewed by the OEIS editors.
- Nothing here is a formal (Lean) proof.
