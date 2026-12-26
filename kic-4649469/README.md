# KIC 4649469: a planet candidate with a 4.575-day orbit

Every 4.57489 days, light from KIC 4649469 drops by about 1.07 percent. **On 22 December 2026 we put it forward as a planet candidate**, and we still do. As far as we know, we were the first to do so. It is not a confirmed planet: nobody has measured a mass. This AI-assisted analysis has not been peer reviewed.

## Why we call it a candidate

A dip that repeats is only a start. A neighboring star can cause one too, and so can two stars that eclipse each other. **So we took this one star and studied it in detail.** We measured 132 dips, compared every second one, looked for a second eclipse, and went back to Kepler's raw pixels to see where the light goes missing. It goes missing at this star, and no check pointed to eclipsing stars. That is why we put it forward. The numbers are in [What we checked](#what-we-checked).

**Why the survey did not.** Our own search of the Kepler data found this signal on 21 December 2026. Then we saw that [Adam Betka's Kepler Bonus Survey](https://github.com/adambetka2/Kepler-Bonus-Survey) had already logged it, at 4.574934 days, in a table that has been public since November 2026 ([signal table](https://github.com/adambetka2/Kepler-Bonus-Survey/blob/f9fb924e0572e49466d40490447eb6adcb30670a/results/kbonus-20261010/compact-signals.csv.gz)). The survey is built for the whole data set. It checks 406,547 light sources with the same automatic rules and limits. One rule asks which star is dimming. Here the evidence was incomplete, so the signal was "held", as one of 60,858. It was not rejected, and it was not listed as a planet candidate. In version 3, updated on 25 December, the signal passes the tests for a transit, but its position comes out 0.8 arcseconds beside the star and narrowly misses the limit (an `offset_chi2` of 15.4, where the [survey's code](https://github.com/adambetka2/Kepler-Bonus-Survey/blob/13cb7943713b503d2dcf93edd16a20f163ad1a6f/pipeline/localizator/position.py) allows 11.83). So it is not among the 1,440 candidates either.

**What our closer look added.** Rules made for a whole data set can be less exact for a single star. That is probably where the difference comes from. We measured the position for this star alone, on the raw pixels over 17 quarters, and tested our method with a hidden dip. We find the dip at the star, within 0.10 ± 0.10 arcseconds.

**Who did what.** Betka's automatic search was the first to log the signal, and we credit that first detection to Betka. We found the signal with our own search too. As far as we know, we were the first to trace it to KIC 4649469 and the first to put it forward as a planet candidate.

[Zenodo archive, first version of 22 December 2026 · DOI 10.5281/zenodo.25512036](https://doi.org/10.5281/zenodo.25512036) · [Newest version](https://doi.org/10.5281/zenodo.25512035) · [Read it on eigenorbit.ai](https://eigenorbit.ai/research/kic-4649469/)

## Update, 25 December 2026

We went back to the raw Kepler pixels and the Gaia data.

- **The dip is at this star.** It lies 0.10 ± 0.10 arcseconds from the catalog position. Version 3 of Betka's survey puts it 0.8 arcseconds away, and on 24 December we wrote here that the position was therefore less certain. Our new measurement does not find that offset. In a test with a hidden dip, the method would have seen it.
- **Correction: the two stars are not equally bright.** We used magnitudes 16.28 and 16.52, which contained light of both stars. Separated, they are 16.51 and 17.58.
- **Correction: the size.** We gave 1.3 to 1.5 Jupiter radii for a star the size of the Sun. With the right brightness and an estimate of each star's radius, it is 1.12 ± 0.08 Jupiter radii if the brighter star dims, and 1.45 ± 0.06 if the fainter one does.
- **New: probably too light to be a star.** A small star in this orbit would make the brighter star brighten and fade by about 94 parts per million. We measure 16 ± 20.

## What we checked

| Check | Result |
| --- | --- |
| Repetition | A drop in all 132 measured transits, across 9 Kepler quarters. Mean depth 1.066 ± 0.006 percent |
| Alternating depths | Odd 1.061 ± 0.008 percent, even 1.071 ± 0.009 percent. No significant difference |
| Second eclipse halfway | 0.0009 ± 0.0042 percent. A second method gives 0.0044 ± 0.0038. None seen, and none at other phases |
| Timing | Constant period. The 129 transits that could be timed scatter by about 2.2 minutes |
| Position | 0.10 ± 0.10 arcseconds from the brighter star, 0.33 from the fainter one, over 17 quarters |
| Mass, if the brighter star dims | Below 62 Jupiter masses (99.7 percent confidence). A star is excluded at 3.8 sigma |
| Mass, if the fainter star dims | Below 187 Jupiter masses. A very small star is still possible |
| Imitations by other stars | [TRICERATOPS](https://doi.org/10.3847/1538-3881/abc6af) gives a false-positive probability of at most 0.00002. It cannot tell a planet from a brown dwarf |
| Another telescope | A weak dip of 1.2 ± 0.5 percent at the predicted times in Zwicky Transient Facility data, 2018 to 2025 |

## The two stars

Gaia DR4 separates the source into two stars, 0.23 arcseconds apart. Kepler blends them, so the light of the second star makes the dip look shallower than it is. The stellar masses and radii are estimates from colors. No spectrum has been taken.

| | Brighter star | Fainter star |
| --- | --- | --- |
| Gaia DR4 | 2101092164353499520 | 2101092164353499392 |
| Magnitude (G), separated | 16.51 | 17.58 |
| Share of the light | 73 percent | 27 percent |
| Estimated mass and radius (Sun = 1) | 0.97 and 0.95 | 0.81 and 0.78 |
| Radius ratio, if this star dims | 0.120 (0.116 to 0.125) | 0.191 (0.186 to 0.199) |
| Size of the object (Jupiter radii) | 1.12 ± 0.08 | 1.45 ± 0.06 |

The position and the shape of the dip both favor the brighter star, but do not prove it. The two stars are probably a pair, about 430 times as far apart as Earth and the Sun: the chance of an unrelated star this bright so close is about 1 in 6,000, and they move almost together. Their Gaia distances disagree, which is common for stars this close to each other.

## What it could still be

A giant planet or a brown dwarf. If the fainter star is the one that dims, a very small star is possible too, and so is an unseen third star. A mass from radial velocities would settle it. Sharp imaging during a transit would show which star dims.

The signal is not among the seven background candidates in [Bienias and Szabó (2025)](https://arxiv.org/abs/2501.09152). We found no entry for this star in the NASA Exoplanet Archive's KOI table, and none for a planet or candidate on its ExoFOP page. If you know an earlier report, please write to hello@eigenorbit.ai.

## See it yourself

The dip is within reach of a small observatory. A long focal length helps, because a star about seven magnitudes brighter sits 20 arcseconds away. The predicted times are good to about three minutes. Middle of the dip in 2027, in UT: 9 June 07:46, 11 July 08:20, 3 August 05:19 and 4 September 05:55 for the southwestern United States; 23 June 01:09, 25 July 01:43 and 17 September 23:19 for the Canary Islands; 16 August 22:43 and 10 October 20:19 for central Europe.

## Reproduce

Data: the [Kepler Bonus light curve](https://archive.stsci.edu/hlsp/kbonus-bkg) for KIC 4649469 and the long-cadence target pixel files of its parent target, KIC 4649476. [`transits.csv`](transits.csv) lists the depth of each of the 132 transits.

- **First version, 22 December.** `light_curve.py DATA_DIR transits.csv` measures the transits, `pixels.py TPF_DIR 464` tests the pixels, and `size.py DATA_DIR` fits the shape. `size.py` holds the old magnitudes and is kept for the record. They need NumPy and Astropy. Save the light curve as `004649469.fits` and Betka's table as `betka.gz` in DATA_DIR.
- **This update.** The scripts, their printed results and two tables are in [`2026-12-25`](2026-12-25/README.md).

## How to cite

Kaphle, A., & EigenOrbit LLC (2026). *KIC 4649469: A transiting planet candidate with a 4.575-day period*. Zenodo, 22 December 2026. https://doi.org/10.5281/zenodo.25512036

The address https://doi.org/10.5281/zenodo.25512035 always leads to the newest version.

Adam Betka's survey logged the signal before we did, so please also cite:

Betka, A. 2026, *Finding and statistically validating exoplanets in Kepler Bonus*, https://adambetka.com/finding-and-statistically-validating-exoplanets-in-kepler-bonus/, code: https://github.com/adambetka2/kepler-bonus

## Sources and acknowledgments

The first detection is from [Adam Betka's Kepler Bonus Survey](https://github.com/adambetka2/Kepler-Bonus-Survey).

Kepler data came from MAST at the Space Telescope Science Institute. The NASA Science Mission Directorate funded US institutions for the Kepler mission. The Association of Universities for Research in Astronomy operates STScI under NASA contract NAS5–26555. We used the [Kepler Bonus background data product](https://doi.org/10.17909/7jbr-w430) by Jorge Martinez-Palomera, Christina Hedges and Jessie Dotson. See the [data paper](https://arxiv.org/abs/2310.17733).

This work uses data from [ESA's Gaia mission](https://www.cosmos.esa.int/gaia), processed by the [Gaia Data Processing and Analysis Consortium](https://www.cosmos.esa.int/web/gaia/dpac/consortium). National institutions, especially those participating in the Gaia Multilateral Agreement, fund DPAC. See the Gaia Collaboration papers on the [mission](https://arxiv.org/abs/1609.04153) and [DR4](https://arxiv.org/abs/2612.06191).

Code is MIT-licensed. Our text and data are under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Third-party data keep their own terms.
