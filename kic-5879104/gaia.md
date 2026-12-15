# Gaia caught one partial eclipse

[Overview](README.md) · [Earlier variability reports](catalogs.md) · [Derived visits](data/gaia-visits.csv) · [Reproduction code](gaia.py)

On 3 December 2014 Gaia observed KIC 5879104 about **2 hours 29 minutes before the center of its shallower eclipse**. The orbit fitted to the first 12 Kepler eclipses predicts a 3.06% loss of light then. The Gaia G measurement was 3.33% below its usual level, the faintest of 85 visits. Across all 85 observation times the model predicts exactly one visit in eclipse. The orbit fitted to all 24 Kepler events makes the same selection and predicts a 3.07% loss.

![All 85 Gaia visits and the brightness of five stars during the predicted eclipse](gaia.svg)

[Gaia DR4](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=csv&QUERY=SELECT+TOP+10+source_id%2Cphot_variable_flag%2Cphot_variable_best_class%2Cphot_variable_score+FROM+gaiadr4.gaia_source+WHERE+source_id+IN+%282053560723360107264%2C2053560723355830400%2C2053560723360108672%2C2053560826439324672%2C2053560826439325440%29) lists this source as `NON_VARIABLE`. The observations are sparse. Gaia missed the deeper eclipse entirely and never came closer than 10.38 hours to its center. We used the Kepler orbit to ask whether Gaia saw a drop **at the predicted time**, without moving the phase or fitting a depth to Gaia.

## How much depends on the detector flags?

Gaia measured the star on nine successive detectors over about 39 seconds. All nine were below their respective medians. These readings share the same observing conditions and contribute to one transit across Gaia’s field of view.

| Measurement | Light loss | Rank from faintest |
| --- | ---: | ---: |
| Gaia G, as delivered | 3.33% | 1 of 85 |
| Mean of the nine normalized detector readings | 3.25% | 1 of 85 |
| Mean with flagged readings excluded throughout | 2.59% | 1 of 83 |
| Same six unflagged detectors required at every comparison | 2.59% | 1 of 53 |
| Sky Mapper measurement alone | 1.38% | 15 of 85 |

[Gaia’s detector documentation](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_photometry/ssec_dm_epoch_photometry_ccd.html) explains that some measurements excluded from a source’s long-term mean still contribute to individual visits. In this visit the photometry processing flags indicate prefiltering of AF3 and outlier rejection of AF6 and AF7 for that mean. The six remaining readings were each low. Dropping any one of those six puts the average between 2.22% and 2.83%.

Four other visits were more than 1% brighter in the delivered G values. All four moved within 1% of baseline with flagged detector readings removed. The figure shows relative brightness. The tables report the same changes as lost light, with the opposite sign.

The Sky Mapper result is weaker. The Kepler model uses a simplified stellar brightness profile and does not correct for the different bandpasses. The offset between the predicted and measured depths is sensitive to the data selection. This test supports the timing of a single eclipse. Gaia alone cannot establish the period here.

## Did the entire field go dim?

We checked four neighbors from the existing field model at essentially the same time. All four transit midpoints fall within 0.20 seconds of the candidate’s midpoint. A negative loss means a brightening.

| Gaia DR4 source | Mean loss across detectors | Rank from faintest |
| --- | ---: | ---: |
| **2053560723360107264** | **3.25%** | **1 of 85** |
| 2053560723355830400 | −0.72% | 66 of 88 |
| 2053560723360108672 | 0.73% | 17 of 82 |
| 2053560826439324672 | 0.17% | 23 of 85 |
| 2053560826439325440 | −0.04% | 51 of 84 |

This argues against a field-wide fluctuation. It cannot exclude a systematic effect confined to this star. We inspected detector data after noticing the low G measurement. The rankings are descriptive and do not account for the many stars examined in the original search.

## Reproduce the measurements

Run from this directory with Python 3.10 or newer and NumPy.

```sh
python gaia.py
```

Run `python gaia_figure.py` to regenerate the [figure](gaia.svg) from the same table.

The default check reads [424 derived visits](data/gaia-visits.csv) and the [Kepler fit parameters](data/models.json) offline. For a source check, run `python gaia.py --download`. That reads ten Gaia DR4 responses, about 489 kB in total. To use stored responses, run `python gaia.py --directory PATH` with the filenames in [the input manifest](data/gaia-sources.csv). Both checks compare SHA-256 hashes and rebuild every entry. An archive change requires manual review.

* We match [visit photometry](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_photometry/ssec_dm_epoch_photometry.html) to individual detector photometry by source and transit ID. The relevant transit is `22147002352296436`. Convert the barycentric times from TCB to TDB using the [IAU linear relation](https://github.com/liberfa/erfa/blob/master/src/tcbtdb.c). The midpoint is BJD TDB 2456994.859349. We average the stellar model over 44 seconds.
* For each flux, divide by the median of the same source and detector at other visits, then subtract from one. Use positive finite fluxes. The detector estimate averages relative losses with equal weights. We avoid the individual formal errors, which Gaia flags as having a known issue.
* For the restricted calculation, require zero `phot_ccd_proc_flags` on the corresponding detector for the measurement **and** its reference values. Require five or more readings for a visit to enter either detector ranking. The additional six-detector check uses only AF1, AF2, AF4, AF5, AF8 and AF9, chosen from the unflagged set at this event.
* In the visit file, losses are fractions and `time_tcb` is barycentric Julian date in TCB minus 2455197.5. Blank values mark unavailable comparisons.

We used public [Gaia DR4](https://arxiv.org/abs/2612.06191) data from ESA and the Gaia Data Processing and Analysis Consortium. [Acknowledgments](README.md#sources-and-acknowledgments) · [Gaia credits](https://gea.esac.esa.int/archive/documentation/GDR4/Miscellaneous/sec_credit_and_citation_instructions/)
