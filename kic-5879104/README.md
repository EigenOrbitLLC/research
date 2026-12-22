# KIC 5879104 shows two eclipses in a 39.794-day orbit

**EigenOrbit LLC · Research · 15 December 2026**

An archival candidate for an eccentric eclipsing binary in the Kepler field. This research note describes an AI-assisted analysis and has not undergone peer review.

**Cite the archived analysis.** [KIC 5879104: An eccentric eclipsing-binary candidate with a 39.794-day period](https://doi.org/10.5281/zenodo.25443579), v1.0.0, Zenodo, 21 December 2026. DOI [10.5281/zenodo.25443579](https://doi.org/10.5281/zenodo.25443579).

**Earlier detections.** [Adam Betka’s planet search](https://github.com/adambetka2/Kepler-Bonus-Survey/blob/38edf29a221a4732ebb2dcc8e99a4bbd305ca22b/results/kbonus-20261010/compact-signals.csv.gz) logged a near-third period at KIC 5879104 and a 39.79269-day signal at nearby KIC 5879107 before our report. Its automated checks dismissed both as planet candidates, the second because it looked like an eclipsing binary. We found the eclipses independently and learned of these entries after publishing. We traced both eclipse sequences to KIC 5879104 as the likely source, measured the unequal spacing and fitted a candidate eccentric orbit. [Survey entries and limitations](catalogs.md#the-earlier-kepler-bonus-planet-search). To our knowledge, ours is the first public report to identify KIC 5879104 as the likely source of both eclipses and to describe the pair as an eccentric binary.

The light drops by about 21%, returns to normal, and drops by about 11% just 8.49 days later. Then the star stays bright for another 31.30 days. The pattern repeats. Two stars passing in front of each other at different points in an elongated orbit explain both the unequal spacing and the different eclipse durations.

![Time between eclipses, measured light curves, and all 12 later timing residuals for KIC 5879104](eclipses.svg)

**A timing test.** We fitted the orbit to 12 early eclipses and used it to predict 12 later ones. Eleven were within 48 seconds of the fitted event times. The last arrived 3 minutes 20 seconds early. The root mean square timing difference was 1.014 minutes. This is a retrospective check. The approximate period was known from the original search, and the 48-second summary was chosen after inspecting the residuals. Kepler integrated these data for about 29.4 minutes per exposure. The sub-minute values describe fitted midpoints, with no claim of sub-minute sampling or absolute timing precision.

[All 24 timings](data/events.csv) · [455 measurements](data/photometry.csv) · [Pixel and ground tests](methods.md) · [24 eclipse images](images.md) · [Prior reports](catalogs.md) · [Run the analysis](#run-the-analysis)

## Could Kepler predict what TESS saw years later?

Yes. The same clock predicted **six more eclipses** in TESS images we had yet to inspect. All six showed a dip among the strongest tenth of the times tested in their sector. Four previously seen events also passed. The ranking windows overlap, so they do not give a discovery probability. The two stars are less than one TESS pixel apart.

[See all ten TESS tests](tess.md) · [Recheck the catalog matches](catalogs.md#a-wider-search-after-the-tess-check) · [Find future eclipses through 2027](tess.md#observing-dates)

## What did Gaia see during the shallower eclipse?

The Kepler orbit placed a single Gaia visit in eclipse out of 85. At that moment the early Kepler fit predicted a **3.06%** loss. Gaia measured **3.33%** in G. That visit was the faintest even after we excluded flagged readings and recalculated each detector’s baseline. The stricter estimate was **2.59%**. All nine detector readings came from the same visit on 3 December 2014.

[Compare the four nearby stars and check the quality flags](gaia.md) · [Reproduce the Gaia test](gaia.md#reproduce-the-measurements)

## Which star dimmed?

The brighter star in these Kepler images is a red giant. [Gaia puts the two stars 12.69 arcseconds apart](catalogs.md#positions-at-the-same-epoch). We checked which star lost light using the original detector pixels and a separate ground-based survey.

- **Kepler pixels.** Using one pixel per quarter with no input period or eclipse times, we recovered two trains at 39.79423 and 39.79449 days. In four spacecraft orientations, the deep and shallow eclipse images both point to KIC 5879104. In those four quarters the combined fits for each eclipse type lie within 0.20 pixel of the target. The next cataloged star is at least 1.21 pixels away.
- **Zwicky Transient Facility.** On five and six nights respectively, ZTF caught the two dips at the times predicted from Kepler. Their fitted depths were 21.6% and 9.1%. At the same phases the red giant showed less than 0.1% loss in either fit.

[Check the images, alternative fits, timing controls and ZTF measurements](methods.md). One unresolved issue is whether a still closer, uncataloged source contributes light.

### Checking all 24 images

We added the remaining five quarters and fitted each eclipse separately. **All 24 images favor KIC 5879104 over the other cataloged stars** that put at least 5% of their modeled light on the measured pixels. When the position could move freely, 23 of 24 fits landed within 0.18 pixel of the target. A position outside the frame fit one image better. It also won six other comparisons on the same detector. It lost all 16 comparisons on the other three detectors.

[See the pixel images, the competing location and all 248 artificial tests](images.md)

We also asked whether two abrupt changes in brightness could explain the events. The orbit fitted to the first 12 eclipses predicted the shape and depth of **all 12 later eclipses** better than the best pair of jumps in the main Kepler Bonus light curve. In simple aperture measurements it won 10 of 12. The two exceptions in quarter 11 still point to KIC 5879104 in the original images.

[Compare the predicted and measured shapes, including the two exceptions](discontinuities.md)

## What was known

The star is **KIC 5879104**, also called TIC 137759612 and Gaia DR3 2053560723360107264. The public [Kepler Bonus light curve](https://archive.stsci.edu/hlsp/kbonus-bkg) comes from pixels collected for the nearby red giant KIC 5879114.

[Heinze et al. (2018)](https://doi.org/10.3847/1538-3881/aae47f) had already flagged this exact star as a possible variable. Their ATLAS catalog lists the variability as `dubious` and leaves the adopted period blank.

ZTF also issued alerts for this star as **ZTF22abbmgvg**. Three exposures from 2022 and 2024 fall inside the predicted deep eclipse. They are already counted in our ground test. ALeRCE’s automated classifier ranked an eclipsing-binary class second. Its [period fields were empty](catalogs.md#ztf-alerts-on-three-nights).

A second binary has a period close to one quarter of ours. If the deep eclipse repeated exactly every quarter of our orbit, Kepler would have caught 46 more. [None of those 46 windows showed a drop above 0.10%](timing-audit.md). Keeping the other binary’s own period and timing gives 47 extra windows, all with losses below 0.14%.

Earlier surveys recorded [variability and related periods](catalogs.md) in this field. In the records we checked, including [both versions of two revised catalogs](catalogs.md#testing-original-and-corrected-binary-catalogs), we found no earlier report of this 39.794-day eclipse pair at KIC 5879104. Our contribution is the source identification and a testable orbital interpretation of publicly available light. If you know an earlier ephemeris or identification, please send the reference to hello@eigenorbit.ai.

## Best-fitting orbit

| Quantity | Estimate from all 24 eclipses |
| --- | ---: |
| Orbital period | 39.79435236 days |
| Reference deep minimum, BJD TDB | 2455036.5450164 |
| Time to the shallow minimum | 8.4945988 days |
| Time from shallow to next deep minimum | 31.2997536 days |
| Eccentricity | 0.481 |
| Inclination | 88.74° |
| Duration, deep and shallow | 6.28 h and 7.18 h |

Extra digits in the clock identify the numerical fit and allow comparisons over many cycles. They are not a statement of measurement uncertainty. Use the deep minimum plus an integer number of periods for a primary prediction. Add the shorter interval for a secondary prediction. Future observations should allow for accumulated period error and possible changes in the orbit.

A circular, edge-on binary would put the two eclipses half an orbit apart. Here the shorter interval takes only 21.35% of the orbit. Both minima have rounded bottoms consistent with partial eclipses. Varying assumptions for the stellar surfaces, light from other sources and ratio of the stellar radii kept the fitted eccentricity close to 0.48. These [sensitivity tests](data/sensitivity.csv) are conditional fits, not confidence intervals. The light curve alone does not determine individual stellar masses or absolute radii. A blended source cannot be completely ruled out. The data favor two stars over a transiting planet.

## Run the analysis

Use Python 3.10 or later and NumPy. The reference run used Python 3.12 and NumPy 2.3.5. Run these commands in the directory containing this file.

```sh
python -m pip install numpy
python reproduce.py
python ground.py
python tess.py
python tess_response.py
python observe.py
```

These checks use only the bundled measurements. The [TESS guide](tess.md#reproduce-the-checks) covers the image files, calibration and an optional observing-site calculation. The ground script tests the fixed phases against 3,752 ZTF measurements. The Kepler script uses 455 observations. It evaluates both models and fits a time offset to each later event. The following options independently re-estimate the orbits and regenerate the figure.

```sh
python reproduce.py --refit
python figure.py
```

To start with the [original FITS file](https://archive.stsci.edu/hlsps/kbonus-bkg/lcs/0058/005879104/hlsp_kbonus-bkg_kepler_kepler_kic-005879104_kepler_v1.0_lc.fits), run one of these commands.

```sh
python reproduce.py --mast --refit
python reproduce.py --fits path/to/kepler-file.fits --refit
```

The first reads the leading 2,558,052 bytes directly from the Mikulski Archive for Space Telescopes. The second accepts the same file on disk. The reader verifies the SHA-256 digest, star identifiers, table layout and time system. Both paths compare the 455 normalized samples with the bundled table before fitting. The script stops on unexpected input. It does not send any data to an archive.

## How to read the result

1. **Select good observations.** We used the `LIGHTCURVE_STITCHED` extension of Kepler Bonus background version 1.0. Retain finite positive fluxes and uncertainties with quality zero. Split at gaps over 0.3 days, clip very large positive residuals and trim a day at each segment edge. The search excluded quarter 4 across the study. This source has data in quarters 2, 3, 6, 8, 11, 12, 13, 15 and 17.
2. **Measure each event.** Use a local linear baseline from both sides of each eclipse within a ±0.72-day window. Exclude the central ±0.22 days from the baseline and fit the core within ±0.21 days. The [selection code](photometry.py) gives the exact cuts. The early split contains 220 measurements, the later split 235.
3. **Fit the stars together.** The [orbital model](orbit.py) solves for conjunctions on a Keplerian orbit and integrates the blocked light over each exposure. It uses two spherical, luminous discs with fixed linear limb-darkening coefficients 0.55 and 0.65 and a 0.2% floor on the local scatter used for weighting. The reference fit assumes no other light. The model omits tides, reflection, light-travel delays across the system and changes in orbital elements.
4. **Check timing without retuning the orbit.** Freeze the period, geometry, depths and eclipse separation from the early fit. Shift the eclipse template in time only to measure the difference between the predicted center and the later data. The reference epoch for the model parameters is BKJD, which is BJD TDB minus 2454833. The event table uses full BJD TDB.

Resolved multi-color photometry through both eclipses could constrain dilution and the relative temperatures. Spectroscopy at several orbital phases could test the binary interpretation and measure velocities.

## Sources and acknowledgments

Kepler data came from MAST at the Space Telescope Science Institute. The NASA Science Mission Directorate funded US institutions for the Kepler mission. The Association of Universities for Research in Astronomy operates STScI under NASA contract NAS5–26555. We used the [Kepler Bonus background data product](https://doi.org/10.17909/7jbr-w430) by Jorge Martinez-Palomera, Christina Hedges and Jessie Dotson. See the [data paper](https://arxiv.org/abs/2310.17733) and [MAST attribution guidance](https://archive.stsci.edu/publishing/data-attributions).

The analysis uses established techniques. See [Kipping on finite exposure times](https://arxiv.org/abs/1004.3741) and [Maxted on eclipsing binary light curves](https://arxiv.org/abs/1603.08484). Our software implements a simplified spherical model.

We used the original Kepler target-pixel data and the [Kepler response model of Bryson et al.](https://arxiv.org/abs/1001.0331). The [MAST data policy](https://archive.stsci.edu/publishing/data-use) describes the archive terms.

Ground measurements are from the [Zwicky Transient Facility](https://irsa.ipac.caltech.edu/Missions/ztf.html) at Palomar Observatory. The National Science Foundation and ZTF partner institutions support the survey. We thank the Caltech Optical Observatories, IPAC and University of Washington operations teams. The [survey](https://doi.org/10.1088/1538-3873/aaecbe) and [data system](https://doi.org/10.1088/1538-3873/aae8ac) are described by Bellm et al. and Masci et al. The NASA/IPAC Infrared Science Archive at Caltech provided the [public data](https://irsa.ipac.caltech.edu/data_use_terms.html) under NASA contract.

This work uses data from [ESA’s Gaia mission](https://www.cosmos.esa.int/gaia), processed by the [Gaia Data Processing and Analysis Consortium](https://www.cosmos.esa.int/web/gaia/dpac/consortium). National institutions, especially those participating in the Gaia Multilateral Agreement, fund DPAC. See the Gaia Collaboration papers on the [mission](https://arxiv.org/abs/1609.04153), [DR3](https://arxiv.org/abs/2208.00211) and [DR4](https://arxiv.org/abs/2612.06191), and the [data credits](https://gea.esac.esa.int/archive/documentation/GDR4/Miscellaneous/sec_credit_and_citation_instructions/).

We used [Fink](https://doi.org/10.1093/mnras/staa3602) and the [ALeRCE broker](https://science.alerce.online/) to trace ZTF alerts. We thank both teams for their public services. See also the ALeRCE papers on [light curves](https://arxiv.org/abs/2008.03311) and [image stamps](https://arxiv.org/abs/2008.03309).

We thank the teams behind SIMBAD and VizieR at CDS, Strasbourg, the AAVSO International Variable Star Index and the Kepler and TESS eclipsing binary catalogs. The code follows the repository’s MIT license. Original archive products and external catalogs retain their original terms and attributions.
