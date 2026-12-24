# KIC 4649469: a planet candidate from a signal first seen by Adam Betka

Every 4.57489 days, light from KIC 4649469 drops by about 1.07 percent. [Adam Betka's Kepler Bonus Survey](https://github.com/adambetka2/Kepler-Bonus-Survey) saw this signal first, at 4.574934 days. Its automated checks left the signal unresolved ("held") because the evidence for which star it came from was incomplete ([signal table](https://github.com/adambetka2/Kepler-Bonus-Survey/blob/f9fb924e0572e49466d40490447eb6adcb30670a/results/kbonus-20261010/compact-signals.csv.gz)). The survey did not reject it, and did not list it as a planet candidate. Credit for the first detection is Betka's.

Our own search recovered the same period, and we followed it up. **We think it is a good planet candidate, and we are putting it forward as one.** We know of no earlier report that does. It is not a confirmed planet: we have not measured a mass. This AI-assisted analysis has not been peer reviewed.

**Update, 24 December 2026.** Adam Betka released [version 3 of the survey](https://github.com/adambetka2/kepler-bonus) on 23 December. In it, the signal passes the transit tests in both kinds of light curve. The survey still does not list it as a candidate. It places the dip about 0.8 arcseconds from the star's position in the Gaia catalog, a little past its limit of three sigma, though no other cataloged star fits better. Our own pixel test found about 0.3 arcseconds, with an uncertainty near 0.5. We have not explained the difference, so where the dip comes from is less certain than this note first said.

[Zenodo archive · DOI 10.5281/zenodo.25512036](https://doi.org/10.5281/zenodo.25512036) · [Read it on eigenorbit.ai](https://eigenorbit.ai/research/kic-4649469/)

## What we added

- **Where the dip comes from.** We tested the Kepler pixels, the step the survey left incomplete. The dip is at this position.
- **Two stars, not one.** Gaia DR4 splits the source in two, so the true dip is about twice as deep as Kepler shows.
- **A size.** We fitted the transit shape with the second star's light included.

The survey also checks transit shape and orbit, so our light-curve tests are an independent repeat of that kind of check.

## What we checked

| Check | Result |
| --- | --- |
| Repetition | A drop in all 132 measured transits, across 9 Kepler quarters. Mean depth 1.066 ± 0.006 percent |
| Alternating depths | Odd 1.061 ± 0.008 percent, even 1.071 ± 0.009 percent. No significant difference |
| Second eclipse halfway | 0.0009 ± 0.0042 percent. None seen |
| Kepler pixels | Brightness at the target falls in 246 of 279 transits over 18 quarters. None of 47 shifted timings gave as strong a signal |
| Position in the pixels | Median offset about 0.3 arcseconds, with an uncertainty near 0.4 by 0.6 arcseconds |

## Two stars, not one

Gaia DR4 separates the source into two stars of similar brightness (G = 16.28 and 16.52), 0.24 arcseconds apart. Kepler blends them. The second star dilutes the transit, so the true drop is about twice what Kepler shows.

| If the transit is on | Radius ratio | Implied stellar density | Object radius for a star the size of the Sun |
| --- | --- | --- | --- |
| Gaia DR4 2101092164353499392 | 0.130 | 1.3 times the Sun | about 1.3 Jupiter radii |
| Gaia DR4 2101092164353499520 | 0.146 | 1.4 times the Sun | about 1.5 Jupiter radii |

These are best-fit values for a circular orbit with assumed limb darkening. We have not calculated full uncertainties. The densities suit Sun-like stars, but we have not measured either star's radius. Kepler's pixels cannot tell us which star is involved.

## What it could still be

An object of this size could be a giant planet, a brown dwarf or a very small star. All three can have similar radii. A mass from radial velocities would separate them. Sharp imaging during a transit could show which star dims.

The two stars have similar motions but not identical ones, so we do not claim they orbit each other.

The signal is not among the seven background candidates in [Bienias and Szabó (2025)](https://arxiv.org/abs/2501.09152). We found no entry for this star in the NASA Exoplanet Archive's KOI table. If you know an earlier report, please write to hello@eigenorbit.ai.

## Reproduce

Data: the [Kepler Bonus light curve](https://archive.stsci.edu/hlsp/kbonus-bkg) for KIC 4649469 and the long-cadence target pixel files of its parent target, KIC 4649476. The scripts need NumPy and Astropy. [`transits.csv`](transits.csv) lists the depth of each of the 132 transits. `light_curve.py DATA_DIR transits.csv` measures them, `pixels.py TPF_DIR 464` tests the pixels, and `size.py DATA_DIR` fits the shape. Save the light curve as `004649469.fits` and Betka's table as `betka.gz` in DATA_DIR.

## How to cite

Kaphle, A., & EigenOrbit LLC (2026). *KIC 4649469: A transiting planet candidate with a 4.575-day period*. Zenodo. https://doi.org/10.5281/zenodo.25512036

The signal was first seen by Adam Betka, so please also cite:

Betka, A. 2026, *Finding and statistically validating exoplanets in Kepler Bonus*, https://adambetka.com/finding-and-statistically-validating-exoplanets-in-kepler-bonus/, code: https://github.com/adambetka2/kepler-bonus

## Sources and acknowledgments

The first detection is from [Adam Betka's Kepler Bonus Survey](https://github.com/adambetka2/Kepler-Bonus-Survey).

Kepler data came from MAST at the Space Telescope Science Institute. The NASA Science Mission Directorate funded US institutions for the Kepler mission. The Association of Universities for Research in Astronomy operates STScI under NASA contract NAS5–26555. We used the [Kepler Bonus background data product](https://doi.org/10.17909/7jbr-w430) by Jorge Martinez-Palomera, Christina Hedges and Jessie Dotson. See the [data paper](https://arxiv.org/abs/2310.17733).

This work uses data from [ESA's Gaia mission](https://www.cosmos.esa.int/gaia), processed by the [Gaia Data Processing and Analysis Consortium](https://www.cosmos.esa.int/web/gaia/dpac/consortium). National institutions, especially those participating in the Gaia Multilateral Agreement, fund DPAC. See the Gaia Collaboration papers on the [mission](https://arxiv.org/abs/1609.04153) and [DR4](https://arxiv.org/abs/2612.06191).

Code is MIT-licensed. Our text and data are under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Third-party data keep their own terms.
