# KIC 6432385: a possible 35.19-day dip we could not confirm

**Result: inconclusive.** Our search of public Kepler data flagged a very faint dip in KIC 6432385 (Gaia DR3 2102384635969841920), repeating every 35.185 days. We tested it again and are not convinced it is real. We are not claiming a planet, a candidate or a detection. We are sharing the numbers so others can check them or avoid repeating the work.

This AI-assisted analysis has not been peer reviewed.

[Read it on eigenorbit.ai](https://eigenorbit.ai/research/kic-6432385/)

## For and against

| Test | Result | Points toward |
| --- | --- | --- |
| Average dip | 179 ± 51 parts per million over 25 events; 19 of the 25 show a drop | Weakly for |
| Same period, shifted timing | None of 97 shifted timings scored as high | For, but this timing was chosen because it scored well |
| Other periods | 35.185 days ranks about 25th of 8,000 trial periods between 16 and 45 days. The best is 39.94 days | Against |
| Simple aperture brightness | 122 ± 52 parts per million, a weaker result | Against |
| Early and late data | 274 ± 83 through quarter 8, 126 ± 64 from quarter 9. The two agree within their uncertainties | Neither |
| Kepler pixels at the star | 0.50 ± 0.44 electrons per second over 31 events; 5 of 47 shifted timings did as well | No clear signal |

The average dip is 3.5 times its uncertainty. That sounds strong, but we searched thousands of periods, and noise alone can produce scores like this in a search that large.

The pixel test does not rule the dip out. A real dip of this depth would give roughly 0.85 electrons per second, which is within the uncertainty of what we measured.

## What would settle it

More precise brightness measurements at the predicted times would help most. The timing is: middle of dip = BKJD 469.4682 + 35.18546 × n, where BKJD = BJD − 2454833. We have not calculated uncertainties for the period or the start time, so predictions far beyond the Kepler data may be well off.

If you know of an earlier report, or can test this, please write to hello@eigenorbit.ai.

## How to cite

Kaphle, A., & EigenOrbit LLC (2026). *KIC 6432385: an inconclusive follow-up*. EigenOrbit Research. https://github.com/EigenOrbitLLC/research/blob/main/kic-6432385/README.md

## Data and scripts

- [`windows.csv`](windows.csv) lists the depth of each of the 25 events. Positive means the star got dimmer.
- [`light_curve.py`](light_curve.py) repeats the brightness tests: `light_curve.py DATA_DIR windows.csv`. It needs NumPy, Astropy and the [Kepler Bonus light curves](https://archive.stsci.edu/hlsp/kbonus-bkg) for KIC 6432385 and its neighbour KIC 6432379, saved as `006432385.fits` and `006432379.fits`.
- The pixel test uses [`pixels.py`](../kic-4649469/pixels.py) with the long-cadence target pixel files of KIC 6432379: `pixels.py TPF_DIR 643`.
