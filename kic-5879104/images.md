# Which star lost light in each of the 24 Kepler eclipses?

**The strongest catalog match was KIC 5879104 in every image.** The nearby red giant was a poor match. One image also admits a good fit from a position outside the frame. That explanation looks convincing on one detector and falls apart on the other three.

![The 24 measured Kepler loss images and a comparison of the two sky positions](images.svg)

The circles mark the predicted position of KIC 5879104. The diamonds mark the brighter red giant KIC 5879114. Each panel shows the star field in detector coordinates, with row number increasing upward. The cutouts are small. The candidate often falls on the very edge. We show the original pixel grid with one fixed color scale. Purple marks an estimated brightening and pale gray marks unobserved areas. Each panel is a fitted difference image derived from many exposures.

The earlier [four-quarter analysis](methods.md#where-the-light-disappears) fitted the location of each type of eclipse after combining events. Here we add five more quarters and examine each event separately. The two tests share the Kepler exposures. The original timing search had already seen all 24 eclipses in the extracted light curve.

## What the images showed

The primary calculation fits the early eclipse profile with a straight line for local brightness in each detector pixel. For a given star we ask how well one scaled image of that star, plus a constant sky level, describes the observed pattern of light loss. We allow only positive light loss or zero. The score is the fraction of variation **across the pixels** that the model explains. A score of 98% is a measure of fit, with no interpretation as a probability that the star is the source.

- In the 24 images the target explained **97.80% to 99.96%** of the spatial variation. No competing catalog position in this comparison exceeded 65.20%. The giant's best nonnegative coefficient was zero in every case.
- Repeating the calculation after dropping each pixel in turn preserved the identification in **680 of 680** comparisons. Many of these fits use almost identical data.
- With all pixels, KIC 5879104 won at each of 27 combinations of response calibration and pointing offset per event. It also won for the wider offset grid. The smallest lead fell to 2.56 percentage points on the wider grid.
- The two [simple-aperture exceptions](discontinuities.md) in quarter 11 are visible here. In orbit 21 B and orbit 22 A the target explains 97.80% and 99.45%, respectively. Their freely fitted locations lie 0.019 and 0.013 pixel from the candidate. The source identification survives the disagreement about amplitude.

## The competing position

We searched each image without providing the list of candidate positions to the location fitter. The nearest cataloged source to the best fit was always KIC 5879104. In 23 of 24 straight-line fits, the separation was less than 0.18 pixel. In **quarter 6, orbit 10 A**, the best fit fell 2.35 pixels from the candidate, beyond the edge of the cutout. Its nearest cataloged star was still KIC 5879104, but another was almost as close. The corner of the detector image can make very different locations look alike.

For that event the outside position explains 99.42% of the image variation against 98.74% at the candidate. Only 0.12% of the modeled light from the outside source lands on measured pixels. The fit requires a peak loss of about 414,000 electrons per second at the source, compared with 653 at KIC 5879104. Such a large extrapolation is sensitive to the faint wings of the detector response. Adding pointing terms or allowing a curved trend moves the fitted position back near the candidate.

We tested the same outside position across all four detector orientations, retaining the 9.34 arcsecond separation and bearing of 181.78° east of north relative to the candidate. Each event got its own fitted depth and sky offset. We removed the usual minimum footprint requirement for this test.

| Quarters | Channel | Images | Better fit at outside position | Range explained there |
| --- | ---: | ---: | ---: | ---: |
| 2, 6 | 24 | 8 | 7 | 98.3–99.4% |
| 3, 11, 15 | 40 | 8 | 0 | 30.7–37.7% |
| 8, 12 | 64 | 4 | 0 | 8.3–9.2% |
| 13, 17 | 48 | 4 | 0 | 72.5–72.9% |

The first row includes the event that suggested the alternative. Across the 12 deeper eclipses its inferred peak loss changes by a factor of 28.8. Across the shallower ones it changes by a factor of 29.6. Both ratios are 1.21 at KIC 5879104. The outside position fails as a single explanation across the detectors. This follow-up was prompted by the outlier. It leaves open the possibility of light from a source unresolved at the candidate's position.

## What happens at other times?

We shifted the predictions by −1.75 days, +1.75 days and a quarter of the 39.794352362-day period, staying within each event's assigned quarter. Of 72 attempts, 62 met the coverage rules. We count a substantial match when KIC 5879104 wins and explains at least half the variation. This is a diagnostic threshold, without a calibrated false-alarm interpretation.

| Brightness model | Substantial matches at predicted times | Target wins at shifted times | Substantial matches at shifted times |
| --- | ---: | ---: | ---: |
| Straight line | 24/24 | 4/62 | 0/62 |
| Line and pointing terms | 24/24 | 8/62 | 0/62 |
| Quadratic | 24/24 | 6/62 | 0/62 |
| Interpolation between side means | 24/24 | 3/62 | 0/62 |

For each of the 62 shifted windows we inserted an eclipse at the target or at the giant, one at a time, with peak loss of 250 or 750 electrons per second. The light followed the measured pointing throughout the exposure sequence. The straight-line fit selected the injected star in **248 of 248** cases. The weakest match explained 59.9%. This checks the sign, scale and ability of the algorithm to distinguish those two positions. Insertion and recovery share a detector calibration, and we reused the same 62 windows. Real errors in that calibration can affect both.

## How we built the comparison

1. Start from the long-cadence target pixel files for KIC 5879114. Keep zero quality flags, finite times and finite pointing measurements. Include measured pixels with valid flux throughout the retained quarter. Use the [early orbital parameters](data/models.json) to integrate the expected loss over each exposure. Do not move the prediction to improve the match.
2. Use samples within 19 hours of the center. Require six samples on each side beyond 0.22 days and at least 60% of the expected integrated profile. Normalize the predicted shape to unit peak and estimate the peak loss per pixel. The alternative side estimator uses the mean on either side to interpolate the trend under the eclipse.
3. Project the [73 Gaia DR4 positions](data/sky.csv) from the [same field query](methods.md#where-the-light-disappears) into each quarter using the FITS world coordinate system. Propagate the 71 sources with both proper motions from epoch 2017.5. Add the eclipse-weighted detector pointing. The four response calibrations are the same ones used in the earlier analysis.
4. Compare all positions with at least 5% of modeled light on the measured pixels. Five to seven sources qualify per event at the nominal registration. About 63% to 75% of the modeled response of KIC 5879104 is retained. Fit a separate nonnegative amplitude and constant spatial background for each candidate by least squares. The nominal kernel interpolates three calibration measurements around the source. Repeat with the nearest kernel and inverse squared distance weights. Shift the entire field by each combination of −0.1, 0 and +0.1 pixel on both axes. Repeat with 0.2 in place of 0.1. Both grids include the unshifted case.
5. Use the [earlier free-location fitter](location.py) on each event, starting with a 0.1-pixel grid across the image and its edges. The sky catalog enters the response interpolation and the comparison after fitting. The algorithm is free to place the signal between stars and outside the measured pixels. A grid plus local optimization can miss other minima.
6. For each of the 24 freely fitted positions from the straight-line model, transfer its angular offset from the target to each of the 24 images using the aperture WCS. Fit directly to the saved pixel losses. Retain the self-fits and all other projections, including positions with very little light in the cutout.

## Reproduce the results

Run from this directory with Python 3.10 or later, NumPy and Astropy. The original archive files total 43,556,353 bytes. With an empty output directory, run the following.

```sh
python all_quarters.py --mast --output test.csv --maps maps.csv
python off_stamp.py --mast --output projected.csv
python image_figure.py > gallery.svg
```

For offline work use `--directory path/to/files` in place of `--mast` in the first two commands. Place the 13 files named in [the original manifest](data/pixel-files.csv) and [the five additional stamps](data/extra-pixels.csv) there, using the archive filenames. Leave the pixel files compressed. Both commands verify file size and SHA-256. The second reads the bundled pixel table. The figure reads the three bundled result tables. Compare regenerated tables to these before substituting local versions.

- [All image tests](data/image-tests.csv) include the coverage failures. Rows with no fitted baseline failed the coverage rule. In the fit columns, `r2` is the spatial score and `omit_wins` is the number of successful single-pixel deletions. The `inner` and `outer` columns summarize the two registration grids.
- [Measured pixels](data/image-pixels.csv) give the line-fit flux loss in electrons per second, the predicted target and giant responses, and zero-based detector coordinates.
- [Projected locations](data/offsets.csv) include all 576 ordered comparisons. Filter by source quarter 6, orbit 10 and eclipse A to reproduce the competing-position table.

[Back to KIC 5879104](README.md) · [Kepler archive](https://archive.stsci.edu/missions-and-data/kepler) · [Gaia archive](https://gea.esac.esa.int/archive/)
