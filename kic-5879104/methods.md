# Independent checks on the two eclipses

[Main result](README.md) · [Earlier reports](catalogs.md) · [Pixel files](data/pixel-files.csv) · [Ground-based data](data/ztf.csv)

Two questions matter for KIC 5879104. Does the period survive if we go back to Kepler’s individual pixels? Does an independent observatory see the same signal at the same position? All tests below are retrospective. The target was selected because its Kepler Bonus light curve looked unusual.

## One pixel, no orbital input

The Kepler spacecraft turned every quarter to keep its solar panels facing the Sun. Our check uses four quarters of the target-pixel files for the brighter neighbor KIC 5879114. They cover all four observing orientations. The light from the candidate falls near the edge of the recorded area.

The following tests need Python 3.10 or later, NumPy and Astropy. The two archive runs read about 44 MB altogether. They check sizes and SHA-256 hashes in the [manifest](data/pixel-files.csv). To work offline, download the eight linked files once, retain the original filenames and replace `--mast` in both commands with `--directory PATH`.

```sh
python -m pip install numpy astropy
python pixels.py --mast
python location.py --mast
```

[The extraction](pixels.py) reads the calibrated FLUX pixels from the original spacecraft target files, independent of the Kepler Bonus processing. It uses the recorded pixel nearest the projected position of KIC 5879104. No eclipse times, period, brightness model or duration from the orbital fit enter this search. The coordinates, quarters and choice to search for dips were already known.

1. Keep zero-quality-flag cadences with usable pointing and flux. Split at gaps over 0.061 days and require a complete centered 49-sample median window. Measure the excess loss relative to that median in units of 1.4826 times the median absolute deviation for each quarter.
2. Retain runs of at least three samples above five scatter units. Gaps of up to 0.065 days inside a run are allowed. Reject runs longer than half a day. Estimate each center using lost light as weights.
3. Divide every gap between centers by each integer yielding a possible period of 2 to 120 days. Match centers within 0.075 days and require at least three distinct cycles. Fit a line to center time versus cycle number. Score one point per hit and subtract one for each predicted but missing dip with at least three retained exposures within the tolerance. Break ties by number of hits, then by timing scatter. Remove the winning events and repeat on the remainder.

| Train | Centers | Fitted period | Covered misses |
| --- | ---: | ---: | ---: |
| Shallow | 6 | 39.794225 d | 0 |
| Deep | 4 | 39.794490 d | 0 |

The fitted gap from shallow to deep modulo the first period is 31.2985 days. The remaining part of that cycle is 8.4957 days. Tight continuity cuts leave only ten dip centers. Missing coverage is excluded from the score. These centers are rough estimates. Use the full light-curve model for precise timing.

The two nearest pixels together give 39.794239 and 39.794658 days. Raising the single-pixel threshold to ten scatter units gives 39.794206 and 39.794112 days. With a wider 73-sample window, nine events remain and the estimates move to 39.794413 and 39.800933 days. Reversing the sign with the default cuts yields zero runs. These choices test sensitivity after seeing the light curve. They give no survey-wide false-alarm probability.

## Where the light disappears

The [image test](location.py) uses the timings and preliminary trapezoids in [eclipse.py](eclipse.py). This check is conditional on the eclipse model. The preliminary fit has a period of 39.79434178 days. Its reference minimum is BKJD 203.5451828 and the second minimum follows 8.4946574 days later. These values were fixed before the ground comparison. They differ slightly from the physical model in the main result.

The [field positions](data/field.csv) are zero-based detector columns and rows for Gaia DR4 sources. We queried the Gaia archive within 0.017° of (292.722142°, +41.10751761°), sorted by G magnitude with a limit of 210. We propagated the [J2017.5 positions](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_main_source_catalogue/ssec_dm_gaia_source.html) to the median date of each quarter using available proper motions, then used the FLUX extension’s sky-coordinate transform. We retained the stamp and a margin of a few pixels. No proper motion was applied if either component was missing. Annual parallax and small time-scale differences in the position propagation were neglected. The published script starts from that field table.

For each eclipse we fit a linear local baseline and a time-integrated loss template to each pixel. Average the loss images with equal weight per event within each quarter and eclipse family. Fit the [Kepler pixel response function](https://arxiv.org/abs/1001.0331) over the whole stamp and beyond its edges, allowing the signal amplitude to be nonnegative. Refine the best grid location before matching it to the field table. The source coordinate chooses a local detector calibration within the channel. It places no constraint on the location of the maximum.

| Quarter | Channel | Deep / shallow events | Deep offset | Shallow offset |
| --- | ---: | ---: | ---: | ---: |
| 2 | 24 | 2 / 3 | 0.161 px | 0.134 px |
| 11 | 40 | 2 / 2 | 0.013 px | 0.017 px |
| 12 | 64 | 1 / 2 | 0.030 px | 0.016 px |
| 13 | 48 | 2 / 2 | 0.053 px | 0.080 px |

The table uses local triangular interpolation of the response and a baseline that includes pointing variations. [All 72 fits](data/positions.csv) combine the eight images with three detector calibrations and three baselines. The calibrations are triangular interpolation, the nearest calibration and inverse-square distance weighting. The baseline options are a line in time, a line with pointing corrections, and a line with an additional uniform background term in the image fit.

All fits favor KIC 5879104. The largest separation from the candidate is 0.1944 pixel. The smallest distance to the next cataloged source is 1.2155 pixels. These are related tests on the same photons. In quarter 12 the shallow fit has a large fractional residual of 0.65 with the basic baseline, reduced to 0.038 with pointing terms. The offsets measure consistency with a projected position. They do not provide astrometric confidence limits or exclude an unresolved companion.

## Independent light from the ground

```sh
python ground.py
```

The [ground test](ground.py) uses [Zwicky Transient Facility measurements](data/ztf.csv) obtained from the [IRSA light-curve service](https://irsa.ipac.caltech.edu/docs/program_interface/ztf_lightcurve_api.html). The predictions used only Kepler data. No time, period or width was optimized on ZTF. Only the amplitude of each eclipse was fitted. The nearby red giant is a comparison star.

| Star | Exposures | UTC dates | Deep / shallow samples | Deep loss | Shallow loss |
| --- | ---: | ---: | ---: | ---: | ---: |
| KIC 5879104 | 1,933 | 789 | 7 / 13 | 21.60% | 9.12% |
| KIC 5879114 | 1,819 | 761 | 7 / 13 | −0.009% | 0.083% |

The seven and thirteen samples span five and six nights, respectively. Removing any one contributing night gives depth ranges of 21.25–22.33% and 8.31–9.31%. In g and r separately, the deeper losses are 21.43% and 21.74%, and the shallower ones 8.24% and 9.87%. The sampling is too sparse to interpret the color difference reliably.

**Input reduction.** Retrieve the identifiers in the `ztf_oid` column with collection `ztf_dr24`. Keep g and r exposures with zero catalog flags, finite times and coordinates, magnitudes between 0 and 30, and positive magnitude error below 0.2. Keep light curves with a median astrometric offset below 0.72 arcseconds and points within 1.4 arcseconds of the proper-motion-corrected position. For a repeated exposure in one band choose the nearest measurement. Split each object ID into annual seasons with a boundary near solar conjunction. The season number is the floor of (MJD − 51544.5 − 79 − RA × 365.25/360)/365.25, with RA in degrees. Require five samples per group. Remove each group’s median magnitude and convert the result to relative flux.

**Times.** The HJD column was checked against a heliocentric correction for Palomar using Astropy. For these samples adding half the exposure time to the UTC MJD agreed within two seconds. We used the exposure midpoint and a barycentric correction to obtain BJD TDB minus 2454833. The site approximation is longitude −116.86°, latitude +33.36°, elevation 1,700 m. The bundled table starts after this reduction. Exposure and object identifiers are preserved.

**Controls.** The integrated template uses 30-second exposures. Count a sample when its template exceeds 1.5% of the maximum possible loss. For the shift check, fit independent nonnegative amplitudes and add the two improvements in unweighted squared residuals. Shift both templates by the same multiple of 1/1001 of the period. Exclude shifts within the longer eclipse width of zero and shifts without coverage of both events. No eligible shift out of 986 equaled the score at the Kepler phase. For the comparison star 658 of 981 shifts did as well or better. The alternative phases are correlated. This is a control on timing agreement, not a calibrated probability of discovery.

See [sources and acknowledgments](README.md#sources-and-acknowledgments) for the missions, teams and data products used here.
