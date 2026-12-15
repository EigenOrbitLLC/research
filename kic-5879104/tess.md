# Ten checks of the Kepler orbit with TESS

**KIC 5879104 · 15 December 2026**
[Main result](README.md) · [Event measurements](data/tess-events.csv) · [Observing dates](data/observing.csv) · [Earlier reports](catalogs.md)

A question we can test years after the Kepler observations is whether the same two eclipses still arrive on schedule. We kept the [Kepler orbit](https://github.com/EigenOrbitLLC/research/tree/28a78e88f037312e598bb7234ef2c361a83db967/kic-5879104) unchanged. It predicted six eclipses in TESS images we had yet to examine. We measured a loss of light in all six, including three of the shallower kind. Four previously seen events served as controls.

This is independent photometry of the same field. The TESS image blends several stars. The [Kepler pixel and ground-based tests](methods.md) give stronger evidence for which star dimmed. A possible eccentric binary remains the interpretation. This check cannot establish priority or confirm an exoplanet.

## What TESS recorded

A is the deeper Kepler eclipse. B follows 8.49460 days later. A loss is the fitted amplitude of the expected dip in the selected aperture, in electrons per second. Rank 1 means that the predicted time had the largest loss among the times tested with that template in the sector.

| Sector | Eclipse | Orbit | Predicted BTJD | Loss | Rank | Sample |
|---:|:---:|---:|---:|---:|---:|---|
| 40 | A | 110 | 2413.92378 | 9.75 | 1/55 | New test |
| 41 | B | 110 | 2422.41838 | 8.61 | 1/50 | New test |
| 54 | A | 119 | 2772.07295 | 9.00 | 1/46 | Earlier control |
| 54 | B | 119 | 2780.56755 | 4.48 | 1/46 | Earlier control |
| 55 | A | 120 | 2811.86730 | 8.67 | 1/50 | Earlier control |
| 55 | B | 120 | 2820.36190 | 3.39 | 1/50 | Earlier control |
| 74 | A | 133 | 3329.19388 | 9.08 | 2/49 | New test |
| 74 | B | 133 | 3337.68848 | 5.12 | 3/49 | New test |
| 81 | A | 138 | 3528.16564 | 8.40 | 1/50 | New test |
| 82 | B | 138 | 3536.66024 | 7.67 | 5/53 | New test |

BTJD is BJD on the TDB time scale minus 2,457,000 days. The table gives predictions to identify the data windows. Its digits do not describe the precision of TESS timing. Sector 14 fell outside the imaging area, in detector columns 2109–2113. Sector 75 contained no predicted center. We kept both in the [sector inventory](data/tess-sectors.json). The eight usable cutouts have 59,768 good exposures in total.

### Fixed test

We set the aperture, template and rule locally before inspecting the six test windows. The previously examined sectors had already shown both eclipses. This was an archival test with no external preregistration. We required at least two covered events of each kind, a positive loss and a rank in the upper tenth at each test time. All six passed. The last one, B in sector 82, passed by one rank.

1. We requested a 5 × 5 pixel [TESScut](https://mast.stsci.edu/tesscut/) image sequence for each returned sector, centered on 292.72213792°, +41.10750132°. We kept finite timestamps, all 25 fluxes finite, and QUALITY equal to zero. Sampling was every 600 seconds in sectors 40–55 used here and 200 seconds in sectors 74–82.
2. We transformed the fixed sky position through the cutout world coordinate system. The primary aperture includes pixel centers within 1.25 pixels. From perimeter pixels beyond 1.8 pixels we retained those at or below the group median of their time medians. At each exposure we subtracted the median of that fixed set from each aperture pixel.
3. We fit an intercept, a straight slope in time and a negative unit-depth trapezoid within 0.72 day of each prediction. Each template was integrated over the exposure. The preliminary full widths were 0.23816 and 0.27380 days with ingress fractions 0.40774 and 0.40339. These are detection templates. The physical fit in the [main analysis](README.md#best-fitting-orbit) has its own contact durations.
4. We required five samples on each side beyond 0.22 day, three within 0.08 day and at least 70% of the template area. All ten events had essentially full area. Control times start 0.72 day after the first usable timestamp, step by 0.45 day and stop before the last timestamp minus 0.71 day. We excluded centers within 0.74 day of either predicted eclipse and applied the same coverage checks.
5. The rank counts controls at least as deep as the event, plus one. The denominator includes the predicted time. The [488 comparison fits](data/tess-controls.csv) overlap in time and can reuse the same exposures with both templates. They are correlated. These ranks cannot be multiplied into a false-alarm probability.

### Background and timing checks

The sky estimate matters. In sector 40 the raw aperture brightened by 35.13 electrons per second, while the estimated background brightened by 44.88. The difference is a loss of 9.75. The observed loss in a blended aperture cannot be read as the fractional depth of an isolated binary.

All ten changes had the dimming sign with 0.85 and 1.80 pixel radii as well. Several radii include identical pixels. As a separate check, we used the median of all 16 perimeter pixels and compared the central 0.10 day with a straight line through the two side medians, 0.20 to 0.45 day away. All ten changes stayed positive. Five of six test events remained in the upper tenth. The shallower event in sector 74 ranked **5/49**, just outside it. One shifted comparison lacked enough side samples for this check.

The main measurement uses the cutout times as served. For a second timing estimate we removed the cutout TIMECORR and projected the TESS position toward the star. The changes nearest the eclipse centers range from −35.1 to +34.1 seconds. The [projected delays](data/tess-delay.csv) use [JPL Horizons](https://ssd-api.jpl.nasa.gov/doc/horizons.html), target −95, center 500@0, geometric ICRF state vectors in km and km/s with TDB epochs. For each prediction we rounded its Julian date to 0.001 day and sampled three 9-hour steps on each side plus the center. We interpolated delay and rate by cubic Hermite segments. The largest error in an alternating-point test on the coarser grid was 0.0012 second or less. That is an interpolation check only.

We slid the exposure-integrated [physical profile](orbit.py) through ±75 minutes in one-minute steps, fitting amplitude and baseline anew. The fitted centers were 19 minutes early to 15 minutes late. We inserted each profile at the measured fixed-time amplitude into the shifted windows. Across events the 90th percentile of the absolute recovered offset ranged from 14.8 minutes to the 75-minute search boundary. Six insertions returned no positive fitted peak. We retained those rows and used only defined offsets for percentiles. TESS supports the predictions and does not provide a precise new clock here.

## Which star lost light

The two leading positions are 12.69 arcseconds apart. A [TESS pixel](https://heasarc.gsfc.nasa.gov/docs/tess/telescope_information.html) spans about 21 arcseconds. We fit a difference image by measuring the amplitude in each of 25 pixels. For every trial source we used a nonnegative loss with a free background plane. Pixel weights are proportional to the reciprocal of the median absolute differences of adjacent good images outside eclipse. The reported score difference is the improvement in weighted squared residuals for the target relative to the red giant. It has no calibrated significance scale.

The target fit better than the giant at all ten events. We compared 10 positions in sector 40 and 11 in the other fields with eclipses. These include the target, five bright sources and faint neighbors within 0.85 pixel of the target in our Gaia cutout. The nominal best fit in nine windows was the target. The other, sector 55 B, favored Gaia source 2053560723360108672. The joint two-star fit allows either sign and shows how the inferred loss can shift between the sources.

We used [MAST response models](https://archive.stsci.edu/missions/tess/models/prf_fitsfiles/start_s0004/00README.txt) sampled at nine subpixels per axis. We interpolated the four grid nodes surrounding the target. Gaia positions use linear proper motion from epoch 2017.5 to each sector, taking unavailable components as zero. We compared the nominal fit, equal weights, a registration fit to the out-of-eclipse image, and eight offsets on a ±0.1 pixel grid. All eleven variants favored the target over the giant in every event. **Across all positions, the target won only four to ten events depending on the variant.** Three outer calibration images had small departures from normalization. The largest subpixel sum error was below 0.003 and separate normalization left all these choices unchanged.

As a two-position check, we added simulated losses to the 488 comparison images. At 6 electrons per second, the fit correctly assigned 426 of 488 target injections and 415 of 488 giant injections. At 12 electrons per second it assigned 474 of 488 correctly for each. These simulations use the same model for generation and fitting. They omit uncertainty in the model and other possible sources.

## Observing dates

The [planning table](data/observing.csv) covers 20 predicted midpoints through December 2027. The next is A on **29 December 2026 at about 03:26 UTC**. An example site at 41.88° north, 87.63° west sees the target very low then. A on 6 June 2027 around 07:35 UTC and B on 12 October 2027 around 04:40 UTC offer longer dark intervals from that location. Check conditions for your site.

The times are geocentric estimates rounded to minutes with a built-in Solar System ephemeris. Changes in the orbit, time standards and future leap seconds remain uncertain. Across these dates the early Kepler solution differs by up to 0.56 minute, leaving out one quarter at a time by up to 4.69 minutes, and fitting independent linear clocks for A and B by up to 5.59 minutes. These comparisons do not give a prediction interval. Allow time before and after each eclipse for a baseline. Resolved photometry that separately measures the faint source and the red giant would be especially useful.

## Reproduce the checks

Run inside this directory using Python 3.10 or later and NumPy. All three commands work offline. The last uses only the standard library.

```sh
python tess.py
python tess_response.py
python observe.py
```

The [3,992 measurements](data/tess-light.csv) cover the ten event windows. Time is in days relative to the prediction and the direction correction is in seconds. Raw and sky are total contributions in the 1.25 pixel aperture. The other flux columns are sky-subtracted. All flux units are electrons per second. The event and comparison tables include 25 fitted amplitudes in row-major order. The [response file](data/tess-response.json) gives epoch-specific positions, nominal profiles, model URLs, hashes, weights and the sensitivity results.

For an additional check install Astropy. The site command uses decimal degrees north and east, an altitude threshold of 30° and the Sun at least 18° below the horizon. These estimates omit atmosphere, terrain, moonlight and weather.

```sh
python -m pip install astropy
python observe.py --site 41.88 -87.63
python tess_fits.py --mast
```

Only the last command requests data from MAST. To use stored cutouts instead, give `python tess_fits.py --directory DIR` a folder with s14.fits, s40.fits and the other seven sector files named the same way. ZIP responses with those stems work too. Include the two Kepler files named in the [rotation comparison](data/rotation-windows.csv). This verifies all time windows, shifted trials, noise estimates and difference images. A fresh cutout can have a different creation date, so the script reports hash changes and checks the measurements. For the calibration check put the 25 response FITS files in a folder under their original names and run `python tess_response.py --models DIR`.

We thank the TESS mission, funded in the US by NASA’s Explorer Program, and the Mikulski Archive for Space Telescopes at STScI. AURA operates STScI for NASA under contract NAS5-26555. We used [TESScut by Brasseur et al. (2019)](https://www.aspbooks.org/publications/523/397.pdf), [TESS full-frame products](https://archive.stsci.edu/missions-and-data/tess/data-products.html), [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/) and the Gaia data credited in the [main analysis](README.md#sources-and-acknowledgments).
