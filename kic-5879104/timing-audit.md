# Could a known binary account for these eclipses?

**KIC 5879104 · 15 December 2026 UTC** · [Main result](README.md) · [Earlier reports](catalogs.md) · [Event measurements](data/quarter-phases.csv)

We found a close numerical coincidence in another part of the Kepler field. [KIC 5286786](https://keplerebs.villanova.edu/overview/?k=005286786) is an eclipsing binary 1.89° away. Its period of 9.9487462 days is almost exactly a quarter of 39.7943524 days. Every fourth predicted eclipse lands within about 2½ hours of the deeper minimum in our light curve.

**Kepler caught the star at 46 other times when the shorter cycle would predict a deep eclipse. The largest drop in those windows was 0.099%.** By comparison, the smallest drop in any of the 12 deep eclipse windows was 17.22%.

![Losses measured at the two eclipse phases and the three intervening phases](quarter-evidence.svg)

## Two predictions, tested separately

First we gave the shorter period its best chance. We placed its first eclipse exactly on the observed deep minimum A and used exactly one quarter of our fitted period. We then measured all three intervening phases with usable coverage.

Next we kept the binary’s own catalog period and time, without moving them to align the stars. The binary predicts a partial overlap with A every fourth cycle. The other three cycles land on 47 well-sampled windows. The largest drop there is 0.132%. The shallower eclipse B is about 8.49 days after A, well before the next event of a 9.95-day clock.

| Times tested | Kepler windows | Median loss in Kepler | ZTF nights | Median loss in ZTF |
| --- | ---: | ---: | ---: | ---: |
| Deep eclipse A | 12 | 18.36% | 5 | 18.94% |
| Shallow eclipse B | 12 | 9.47% | 1 | 9.29% |
| A plus one quarter orbit | 16 | 0.006% | 2 | 0.55% |
| A plus half an orbit | 15 | −0.022% | 1 | −1.31% |
| A plus three quarters | 15 | 0.043% | 3 | 0.89% |

These numbers average the middle half of each eclipse window. The deepest point in a fitted eclipse can be larger. For Kepler, the reference light level is the mean of the two medians at 0.75–2 eclipse widths on either side. We require at least two samples on each side, three in the middle and a single observing quarter. We use the [original data cuts](photometry.py) and [fixed widths](eclipse.py). For [ZTF](methods.md), we average the normalized losses per night. A negative loss indicates a brightening. ZTF is sparse, particularly at B. The ZTF measurements here also appear in the main analysis.

This rules out a regular sequence of comparable 9.95-day eclipses as the explanation for the deep minima. It does not rule out smaller signals, variable contamination or an unresolved blend. The 46 and 47 windows largely overlap between tests. They should not be added together.

## How we found the coincidence

A nearby-star search can overlook contamination elsewhere on the detector. Following the principle of [Coughlin et al. (2014)](https://arxiv.org/abs/1401.1240), we compared timing across the field. We used our own tolerances. We compared every catalog period with our measured period, its integer multiples and its subdivisions by 2 through 8. We kept relative period differences up to 0.1%.

For each candidate eclipse A and B separately, we selected the best matching subcycle and propagated it for the nearest whole number of shared cycles to 1,400 days. A warning required times to agree within three hours at both ends. A looser 12-hour check is shown for context. The counts below refer to rows. Some are different records of the same physical system.

| Catalog | Rows retrieved | Period neighbors | Within 12 h of A / B | Within 3 h of A / B |
| --- | ---: | ---: | ---: | ---: |
| [Kepler eclipsing binaries](https://keplerebs.villanova.edu/) | 2,920 | 11 | 1 / 0 | 1 / 0 |
| [Cumulative Kepler objects of interest](https://exoplanetarchive.ipac.caltech.edu/docs/API_kepcandidate_columns.html) | 9,564 | 47 | 1 / 0 | 0 / 0 |
| [DR25 threshold-crossing events](https://exoplanetarchive.ipac.caltech.edu/docs/API_tce_columns.html) | 34,032 | 121 | 3 / 2 | 1 / 0 |

Both three-hour warnings point to KIC 5286786. The EB entry has offsets of +2.458 and +1.926 hours. DR25 event 5286786-2 has offsets of +2.435 and +1.924 hours. No single catalog entry matches both minima under our three-hour test. Two EB rows, KIC 3544694 and 5036966, have times outside the expected range in the [catalog’s stated units](https://keplerebs.villanova.edu/about). Their periods of 3.8457 and 62.735 days fall outside all the tested ratios. We excluded their times.

Matching periods can occur by chance, especially when searching many integer ratios. A match to a single phase is a reason to inspect the light curve. Absence of a match cannot establish priority.

## Reproduce the checks

Use the Python and NumPy setup in the [main note](README.md). The two commands below run offline. The first recalculates the timing offsets in the [179-row subset](data/period-neighbors.csv). The second checks the ZTF windows and summarizes the archived Kepler and ZTF measurements.

```sh
python period_neighbors.py
python quarter_phases.py
```

To verify Kepler as well, run `python quarter_phases.py --mast` or supply the original file with `--fits path/to/lightcurve.fits`. Add `--figure quarter-evidence.svg` to draw the plot.

For the full period check, get the default CSV from **Download Catalog** on the [Villanova homepage](https://keplerebs.villanova.edu/), then download [KOIs](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+kepid%2Ckepoi_name%2Ckoi_period%2Ckoi_time0bk%2Ckoi_duration%2Ckoi_depth%2Ckoi_disposition%2Cra%2Cdec+from+cumulative+order+by+kepid%2Ckepoi_name&format=csv) and [TCEs](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+kepid%2Ctce_plnt_num%2Ctce_period%2Ctce_time0bk%2Ctce_duration%2Ctce_depth+from+q1_q17_dr25_tce+order+by+kepid%2Ctce_plnt_num&format=csv) from the NASA Exoplanet Archive. Run `python period_neighbors.py --catalogs eb.csv koi.csv tce.csv` in that order. It checks whether the newly selected rows agree with the snapshot. Live catalogs can change.

| Source CSV | SHA-256 on 15 December 2026 |
| --- | --- |
| Villanova | `c255a181bfb0674a38331b67479c7779f1ef090ac81e5782cae117f688f3f12a` |
| KOI | `d73e88efe0792aa49e550ce910b9a1f23c9d443afae3acd135b305a4abb3ab1e` |
| TCE | `86c0894ec07218fedd657698171ec32579cad924bfaa84677f5c2f5978fb3a2b` |
