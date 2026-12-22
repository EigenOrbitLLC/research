# EigenOrbit Research

Research by [EigenOrbit LLC](https://eigenorbit.ai/), an independent Texas software company. [Read the notes on our website](https://eigenorbit.ai/research/).

### [An uneven pair of eclipses in KIC 5879104](kic-5879104/)

**15 December 2026** · Kepler recorded a deep eclipse and a shallower one just 8.49 days later. The next deep eclipse took another 31.30 days to arrive. Our fit to 24 eclipses suggests two stars in an eccentric 39.794-day orbit. Later observations from the Zwicky Transient Facility agree with the timing.

[![Measured Kepler eclipses and later timing residuals](kic-5879104/eclipses.svg)](kic-5879104/)

ATLAS flagged possible variability, and [Adam Betka’s survey](https://github.com/adambetka2/Kepler-Bonus-Survey/blob/38edf29a221a4732ebb2dcc8e99a4bbd305ca22b/results/kbonus-20261010/compact-signals.csv.gz) logged a related signal at nearby KIC 5879107, which its automated planet search dismissed as binary-like. We found the eclipses independently. Our [24 eclipse images](kic-5879104/images.md) favor KIC 5879104 as the source of both dips. We measured the unequal intervals and fitted a candidate eccentric orbit. To our knowledge, ours is the first public report to identify KIC 5879104 as the likely source of both eclipses and to describe the pair as an eccentric binary. It remains a candidate. This AI-assisted analysis has not been peer reviewed.

[Zenodo archive · DOI 10.5281/zenodo.25443579](https://doi.org/10.5281/zenodo.25443579) · [Earlier survey detections](kic-5879104/catalogs.md#the-earlier-kepler-bonus-planet-search)

[Reproduce the orbit](kic-5879104/#run-the-analysis) · [Check the pixels and ground data](kic-5879104/methods.md) · [Earlier reports](kic-5879104/catalogs.md)

### Follow-up notes on Kepler signals

- [KIC 4649469](kic-4649469/): **a planet candidate.** [Adam Betka's survey](https://github.com/adambetka2/Kepler-Bonus-Survey) saw the 4.57-day signal first and left it unresolved. We followed it up and are putting it forward as a candidate. Gaia sees two stars there, so the true dip is about twice as deep as Kepler shows. No mass has been measured. [Zenodo archive · DOI 10.5281/zenodo.25512036](https://doi.org/10.5281/zenodo.25512036).
- [KIC 6432385](kic-6432385/): **inconclusive.** We looked at a very faint possible dip every 35.19 days and could not confirm it. The measurements are included.

Other work includes a [correction to a wormhole crossing-time formula](wormhole-traversal-time/) and our open combinatorics project below.

---

## 638 new terms for eight no-three-in-line sequences in the OEIS

EigenOrbit Research · November 2026 · AI-assisted, independently checked

**Why we did this.** We set aside some of our compute for open mathematics. Our founder pointed AI agents at
well-defined gaps in the OEIS, and we publish only what independent programs confirm. This is the first result.

**The problem.** Put k dots on the points of an n × n square grid so that no three dots lie on one straight line, in
any direction. Count the different placements, treating rotations and mirror images as the same. Asking the same
question on a triangle-shaped grid (points in rows of 1, 2, …, n) gives a second family. The OEIS records these counts
as A235455–A235458 (square grid, 4 to 7 dots) and A234351–A234354 (triangle-shaped grid, 3 to 6 dots).

**What's new.** When those eight sequences were added to the OEIS in 2013–14, they were computed up to n = 14 (square)
and n = 17 (triangle-shaped). This repository extends them by **638 terms**, as far as n = 500 for 3 dots on the
triangle-shaped grid.

Most of these, **483 terms**, are the easy case: 3 dots on the triangle-shaped grid. There, the full count of
placements was already published up to n = 500, so we added the symmetry step and checked the published count with
our own. The other **155 terms** (4 to 7 dots) have no known formula, so their symmetric counts needed a computer
search.

| Sequence | Grid | Dots | In the OEIS | New terms | Largest new term |
|---|---|---|---|---|---|
| [A235455](https://oeis.org/A235455) | square | 4 | n ≤ 14 | 41 | a(55) = 431,946,744,822 |
| [A235456](https://oeis.org/A235456) | square | 5 | n ≤ 14 | 10 | a(24) = 60,299,283,685 |
| [A235457](https://oeis.org/A235457) | square | 6 | n ≤ 14 | 6 | a(20) = 563,665,048,731 |
| [A235458](https://oeis.org/A235458) | square | 7 | n ≤ 14 | 2 | a(16) = 1,018,359,957,093 |
| [A234351](https://oeis.org/A234351) | triangle-shaped | 3 | n ≤ 17 | 483 | a(500) = 54,574,203,089,313 |
| [A234352](https://oeis.org/A234352) | triangle-shaped | 4 | n ≤ 17 | 61 | a(78) = 619,608,720,794 |
| [A234353](https://oeis.org/A234353) | triangle-shaped | 5 | n ≤ 17 | 25 | a(42) = 780,687,849,326 |
| [A234354](https://oeis.org/A234354) | triangle-shaped | 6 | n ≤ 17 | 10 | a(27) = 521,042,503,252 |

**How sure are we?** Burnside's lemma is classical mathematics. What we added is the computation:
- **504 of the 638 terms** rest on an independent recount of everything, including the raw totals;
- **134** depend on the published raw-total tables, which we didn't recompute.

[`docs/METHOD.md`](docs/METHOD.md) has the term-by-term table. Every term's symmetric counts were produced by two
separately written programs that had to agree. On top of that:
- every sum divides exactly, as the lemma requires;
- every term already in the OEIS is reproduced;
- a brute-force script, which lists every placement directly, recounts A234351 up to n = 22;
- a full re-run of every logged count passed: 1,221 checks, 0 failures.

**Check it yourself.** You need Python 3, and it takes about a minute:

    python evidence/verify_all.py

## What's in this repository
- [`docs/METHOD.md`](docs/METHOD.md): the full write-up, covering the problem, Burnside's lemma, the programs, the
  checks, the history and references.
- [`paper/oeis_no_three_in_line.pdf`](paper/oeis_no_three_in_line.pdf): a two-page summary with figures.
  [`paper/oeis_explainer.mp4`](paper/oeis_explainer.mp4) is a short explainer video (1 min 45 s). Both are generated from the
  data by the scripts in `paper/`.
- [`oeis/`](oeis/): the eight b-files, in the OEIS's format.
- [`evidence/`](evidence/): every program, run script, log and input file behind the terms.
  [`evidence/README.md`](evidence/README.md) maps each term to the programs and logs it came from.
- [`wormhole-traversal-time/`](wormhole-traversal-time/): a separate note. The crossing-time formulas in a 2026
  Phys. Rev. D wormhole paper (Mehulić and Prokopec) contain a slip that does not change its conclusions; the note gives
  the corrected formulas, a one-command numerical check, and a Lean proof in [`lean/`](lean/).

## Credit and status
- Most of the raw totals (every placement, with rotated and mirrored copies counted separately) come from
  R. H. Hardin's OEIS tables (2011). For 3 dots on the triangle-shaped grid, the table was extended to n = 500 by
  N. J. A. Sloane (2016), using an exact gcd formula by David Bevan (2012). The eight sequences were created by
  Heinrich Ludwig (2013–14).
- Our part is the symmetry counts, the raw totals we recounted ourselves, the combination and the checks.
- The terms have not yet been reviewed by the OEIS editors, and they have not been formally verified (for example,
  in Lean).
- This is reference data related to the no-three-in-line problem, which Henry Dudeney first posed in 1900. It does
  not solve that problem. The big open question there is how many dots fit on a large n × n grid with no three in a
  line. It's never more than 2n, and 2n has been reached on grids as big as 78 × 78. Since Guy and Kelly (1968), the
  conjecture is that very large grids fall short of 2n, at about 1.8n. That question is still open.

## Versions
- **Version 1 (27 Nov 2026):** 637 new terms.
- **Version 2 (29 Nov 2026):**
  - one more term, A235458 a(16), from our own raw count;
  - all programs, logs and inputs published, with a one-command verifier;
  - a full re-run of every logged count passed;
  - the full write-up, the two-page summary and the video.
- **Version 3 (30 Nov 2026):** the same 638 terms, with the story told more plainly:
  - why we did this;
  - which 483 terms were the easy part, where the full count was already published;
  - the big open question, which this work doesn't solve;
  - the same three points added to the video.
- **4 Dec 2026:** added [`wormhole-traversal-time/`](wormhole-traversal-time/), a correction note on a wormhole paper,
  with its Lean proof in [`lean/`](lean/). The OEIS terms are unchanged.

## License
The KIC 5879104 analysis includes [credits and source terms](kic-5879104/#sources-and-acknowledgments) for the external astronomical observations.

Code is MIT-licensed (see [`LICENSE`](LICENSE)). Data and documents are under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), like the OEIS data they extend.

Contact: hello@eigenorbit.ai
