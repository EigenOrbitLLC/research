# Can an abrupt jump account for the eclipses?

A jump in a star's recorded brightness can look like a transit after a moving baseline is removed. A useful test is to go back to the stitched brightness measurements. Ask whether the star fades and returns as the earlier orbit predicts, or whether an abrupt change in level describes it better.

**In the main Kepler Bonus light curve, the early prediction fit all 12 later eclipses better than any pair of abrupt jumps we tried.** In the closest case, the best pair of jumps left 3.51 times as much root mean square (RMS) error as the early prediction. The comparison used the early orbit's predicted times, shapes and depths. We fitted only the local brightness and slope. The simple aperture measurement gave two exceptions, described below.

![Twelve measured eclipses and the forecast from the early orbit](forecast.svg)

The figure shows 235 measurements from the [published central windows](data/photometry.csv) and the model computed from the first 12 eclipses. The plotted points use the original local normalization. The ratios use a separate fit across a wider window at each event. [Chart source](forecast_figure.py) and [all forecast comparisons](data/forecast-shape.csv).

## The 12 later events

We used the [early model](data/models.json) from quarters 2–8 to predict 12 events in quarters 11–17. Each comparison uses a 38-hour window centered on that forecast. We applied the same coverage rule to windows 1.75 days earlier and later and a quarter of an orbit later. Of 36 displaced windows per column, 33 had enough usable data. The main comparison fixes the orbital parameters, timing and depth before fitting the later window. A second calculation allows the amplitude to vary.

| Stitched light curve | Lower RMS than one jump | Lower RMS than a box | Lower RMS than two independent jumps | Lowest two-jump RMS / orbit RMS |
|---|---:|---:|---:|---:|
| Point spread function (FLUX) | 12/12 | 12/12 | 12/12 | 3.51 |
| Simple aperture (SAP_FLUX) | 12/12 | 10/12 | 10/12 | 0.88 |
| Flattened PSF (PSF_FLAT_FLUX) | 12/12 | 12/12 | 12/12 | 3.57 |

None of the 33 displaced windows in any column favored the fixed-depth forecast over even one step. The three [Kepler Bonus columns](https://archive.stsci.edu/hlsp/kbonus-bkg) share the same telescope exposures. They show how sensitive the result is to extraction. There are 12 tests of the later eclipses, each viewed three ways.

**What happened in quarter 11?** In SAP_FLUX, the A eclipse on orbit 22 and B eclipse on orbit 21 are shallower than predicted. The two-jump / orbit RMS ratios there are 0.96 and 0.88. Letting the eclipse amplitude vary gives factors of 0.771 and 0.763 relative to the prediction. That version fits all 12 later aperture windows better than either type of two-edge model. Extra light in the aperture could reduce the apparent depth. This comparison alone cannot determine the cause. See the [original pixel localization](methods.md) for the separate question of which star dimmed.

## What the models can do

We require finite positive flux, finite time and zero SAP_QUALITY. We keep at least 24 measurements, including at least six before and six after the nominal eclipse. The summed exposure overlap must exceed 60% of the area of a reference trapezoid. The widths are 6.5 hours for A and 8 hours for B. Ingress and egress each occupy one quarter of the width. Flux is divided by the local median outside that reference profile.

All alternatives have a local straight baseline. A single jump can have either sign. Two jumps can occur at any pair of gaps leaving at least six measurements outside on either side and two between the jumps. Their sizes are free. The box version makes the second jump return the light to the original trend. We minimize unweighted RMS for each model, without penalizing any search over edges. We use the same measurements for every model within a window. A ratio above one favors the eclipse.

For the fixed forecast the baseline multiplies the early model intensity. The scaled diagnostic fits a baseline plus a multiple of the predicted loss. The diagnostic and the additional template comparisons below require a positive fitted loss to count a win.

## A separate check using all 24 events

Here the centers come from the **full fit**, so this comparison uses information from the later eclipses. We tried a rough trapezoid with the widths above and a second trapezoid from the earlier [pixel analysis](eclipse.py). Each allows a free depth. We also compared the result after dropping any one point and after adding a step anywhere. Those changes left the rough fitted loss positive in all 24 windows in all three columns.

| Shape with free depth | Better than one jump | Better than a box | Better than two jumps |
|---|---:|---:|---:|
| Rough trapezoid | 24/24 | 11/24 | 11/24 |
| Previously fitted trapezoid | 24/24 | 24/24 | 24/24 |

These counts were the same for all three columns. There were 41,302 possible pairs of edges across the 24 main windows. The rough shape often fits worse than a box. The previously fitted shape has the advantage of having been informed by this star's data.

Each column also had 64 usable displaced windows. Zero favored the rough shape over a step. One favored the fitted trapezoid over a single step in the flattened column at BKJD 221.9882, with a fitted loss of 0.036% and less than 0.1% improvement in RMS. No displaced window favored a trapezoid over both jumps. Adding a 10% artificial dimming or step to each displaced window recovered the correct type in 64/64 cases per column, including the original gap of every artificial step. These large additions check the code at high contrast. They give no sensitivity estimate for shallow transits.

This test addresses one class of instrumental explanations. It does not exclude every calibration effect, another unresolved binary, or every contaminating source. The orbital fit follows the exploratory selection of this star and its approximate period. These are retrospective checks on the same observations. No formal detection probability or claim of priority follows.

## Reproduce the comparison

Use NumPy, Python 3.10 or later and the same [pinned Kepler Bonus FITS file](https://archive.stsci.edu/hlsps/kbonus-bkg/lcs/0058/005879104/hlsp_kbonus-bkg_kepler_kepler_kic-005879104_kepler_v1.0_lc.fits) as for the timing analysis.

```sh
python discontinuities.py --forecast --fits local.fits --output forecast-check.csv
python discontinuities.py --fits local.fits --output shape-check.csv
```

Omit `--fits local.fits` to read the pinned byte range from MAST. Output paths must be new. Compare with the [12-event forecast table](data/forecast-shape.csv) and the [24-event table](data/discontinuities.csv). Times are BKJD in days. RMS values and fitted trapezoid depths are fractions of the local brightness. The scaled orbit coefficient is relative to the early model. The four case labels refer to shifts of 0, −1.75, +1.75 and +9.948588 days. The event number is the zero-based data row in [events.csv](data/events.csv). Empty measurements mean insufficient coverage. The edge fields in the 24-event table identify the first cadence after each fitted change. [Analysis code](discontinuities.py).
