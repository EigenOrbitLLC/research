# Photometric follow-up of three eclipsing-binary candidates in Kepler data

**Kaphle, A., & EigenOrbit LLC** · Research note · Version 1.0.0 · 28 December 2026 UTC

[Zenodo record](https://zenodo.org/records/25705750) · [DOI 10.5281/zenodo.25705750](https://doi.org/10.5281/zenodo.25705750) · [Download the archived ZIP](EigenOrbit-Kepler-three-candidates-v1.0.0.zip)

This AI-assisted research note examines three eclipsing-binary candidates. It has not been peer reviewed. We make no priority claim.

| Kepler target | What we tested | Evidence |
|---|---|---|
| KIC 11191453 | Do both dips drift together? | [Quarterly timing offsets](11191453-timing.csv) |
| KIC 11862160 | Which star loses light in each dip? | [122 difference images, measured separately](11862160-images.csv) |
| KIC 9016742 | Does the signal repeat every 282 days? | [Ground observations](9016742-ground.csv) and [period tests](9016742-periods.csv) |

## Check the results

Keep the [Kepler measurements](kepler-windows.csv) and the four tables above beside [check_results.py](check_results.py). With Python 3 and NumPy installed, run this command from the repository root.

```sh
python kepler-three-candidates/check_results.py
```

The script checks the reported statistics from the derived tables. Reprocessing the original telescope images is outside its scope. The ZIP above is the unchanged Zenodo deposit. The GitHub copy of this note adds navigation, citation links and run instructions.

## Abstract

We report a targeted reanalysis of three Kepler signals with earlier survey records. Near KIC 11191453, a shared timing drift reduced the error in predicting shallow-dip times from 5.90 to 0.80 minutes RMS in 13 tests, each withholding one quarter. Near KIC 11862160, separate tests of the two dip sequences favored the fainter source in 121 of 122 Kepler difference images. Near KIC 9016742, two nights of Zwicky Transient Facility photometry favor a 282.0593-day cycle over a 564-day cycle previously flagged in a neighboring aperture. The narrower dip still lacks a clean detection on an intervening cycle. We interpret these as strong eclipsing-binary candidates. Close blends remain possible. This AI-assisted work has not been peer reviewed. We make no discovery-priority claim.

## What this analysis adds

The source labels below name the favored positions. Kepler can combine light from several stars. Recurring dips, their location and the physical identity of the eclipsing bodies are different questions.

### KIC 11191453 · Gaia DR3 2129693279285008768

**Earlier record.** Adam Betka’s [Kepler Bonus survey](https://github.com/adambetka2/kepler-bonus#catalogue) searched for planetary transits. In the December 25 revision, the [PSF](https://github.com/adambetka2/kepler-bonus/blob/13cb7943713b503d2dcf93edd16a20f163ad1a6f/catalogue/v3/dismissed/psf-2.parquet) and [aperture](https://github.com/adambetka2/kepler-bonus/blob/13cb7943713b503d2dcf93edd16a20f163ad1a6f/catalogue/v3/dismissed/sap-6.parquet) dismissal tables already recorded a 1.18338234-day signal. Both list a binary occultation flag. The aperture entry adds an ellipsoidal mass-ratio flag. These are explicit earlier binary clues. A planet-screening rule cannot determine the companion masses.

**Our result.** The flattened light curve dimmed in all 644 usable deep windows and 658 shallow windows, by median fractions of 2.89% and 0.61%. A fixed clock leaves a common drift of approximately 14–16 minutes peak to peak. Using the curvature of the deep-dip sequence to predict the shallow one reduced the root mean square timing error to 0.80 minutes, versus 5.90 for a fixed period and 12.08 for the opposite curvature. In aperture flux the corresponding errors were 1.44, 5.12 and 11.35 minutes. These are errors on fitted quarterly offsets, not on individual eclipses.

**Scope.** Shared timing supports an eclipsing pair. Earlier pixel comparisons in the KIC 11191444 aperture favor the fainter KIC 11191453 position. A neighbor about 1.2 arcseconds away and residual position offsets prevent a unique component identification. The drift does not establish the presence of a third star. TESS blends the field and the ground data have not independently established both dip sequences.

### KIC 11862160 · Gaia DR3 2130042614743491328

**Earlier record.** Betka’s [December 23 candidate table](https://github.com/adambetka2/kepler-bonus/blob/e629aa34e30218db993d8a039ade0857105a87f4/catalogue/v3/candidates.parquet) already placed BOI-2130042614743491328-3 on the source at 20.68271584 days. The [December 25 passing-detection table](https://github.com/adambetka2/kepler-bonus/blob/13cb7943713b503d2dcf93edd16a20f163ad1a6f/catalogue/v3/passed.parquet) has signal 2130042614743491328:03, product sap_flat, 18 localization quarters and secondary phase 0.305336, with a secondary multiple-event statistic of 13.89. The table already contains evidence for unequal spacing. The object-of-interest label does not establish a planet or a physical binary.

**Our result.** We recover a 20.682764-day period and phase 0.304940, giving successive gaps of 6.3070 and 14.3758 days. We compared the missing light for each dip against two positions separated by about 8.9 arcseconds. All 61 first-dip images and 60 of 61 second-dip images favor KIC 11862160 over brighter KIC 11862152. Removing the nine initially inspected windows gives 57/57 and 55/56. The exception in quarter 8 is included. Across 17 quarters the ratio of the second to first mean fitted light losses is 0.527. Resampling paired quarter means gives a central 95% interval of 0.465–0.591. These are ratios of lost light, not stellar radii.

**Scope.** The spacing is consistent with an eccentric eclipsing binary if the dips are produced by the same two stars. Coincident variability and unresolved blends remain possible. TESS did not independently confirm the sequence across 13 examined sectors. The second dip phase was selected using the full Kepler data. The image test uses the same photons as the survey.

### KIC 9016742 · Gaia DR3 2127090700903603200

**Earlier record.** [Villanova’s entry for KIC 9016734](https://keplerebs.villanova.edu/overview/?k=9016734) lists two depths, a 564.1300 ± 0.0074 day period, separation 0.2912 in phase, FP and InCat=False. This already describes two eclipses separated by about 164.3 days. The [catalog methods](https://arxiv.org/pdf/1602.05932#page=4) explain how a neighboring eclipsing binary can trigger a false identification on the aperture target. [NASA DR25](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+kepid%2Ctce_period%2Ctce_dikco_mra%2Ctce_dikco_mdec+from+q1_q17_dr25_tce+where+kepid%3D9016734&format=csv) recorded offsets toward the fainter source at other trial periods. [Dumond et al., Table 6](https://arxiv.org/pdf/2510.14687#page=11) listed the events near Kepler days 666.0 and 1230.1 among ambiguous symmetric events. [ZTF alerts](https://alerce.online/object/ZTF18abikqmw) preceded this analysis.

**Our result.** The Kepler difference positions favor KIC 9016742. Two narrow and two broad dips recur at a spacing of approximately 564.119 days. Kepler missed key windows that distinguish that period from half of it. The shorter period predicts additional broad dips. On 28 April 2019 and 1 July 2025 UTC, the target dimmed by 0.198 and 0.311 mag relative to two simultaneous comparison stars. These are three exposures over two nights. The central narrow dip on an intervening cycle remains unobserved in the clean matched data. A period of 141.03 days predicts four extra covered Kepler windows, all showing under 0.06% absolute core change, compared with roughly 31–39% measured in the original unflattened windows.

**Scope.** The evidence favors 282.0593 days under a stable repeating model. Kepler alone cannot distinguish the two longer schedules, and alerts motivated the archival check. The shorter period remains a proposal. A clean narrow dip exclusive to that schedule would discriminate further.

## Measurement notes

We used [Kepler Bonus Background light curves at MAST](https://archive.stsci.edu/hlsp/kbonus-bkg), Kepler target pixels and [ZTF through IRSA](https://irsa.ipac.caltech.edu/docs/program_interface/ztf_lightcurve_api.html). We repeated the measurements in archived light curves with recorded checksums. Multiple extractions share the same Kepler photons. Dates of repository revisions establish the contents of those revisions, not the moment a particular researcher first recognized a system. No exhaustive priority search is possible.

| KIC | Reference center | Trial period | Second dip delay | Core half-width | Baseline ranges on each side |
|---|---:|---:|---:|---:|---:|
| 11191453 | 133.839041 | 1.183381244 | 0.591691 | 0.022 | 0.080–0.134 |
| 11862160 | 871.189785 | 20.682764080 | 6.307001 | 0.035 | 0.080–0.155 |
| 9016742 | 501.518258 | 282.059298755 | 164.346985 | 0.117 | 0.62–1.05 |

All times are in days. Reference centers are BJD TDB minus 2454833. The digits identify tested schedules and do not specify prediction uncertainties.

- **kepler-windows.csv** records mean fractional loss relative to a straight line through the two baseline medians. A and B are the two candidate dip types. X and Y are comparison phases at one quarter and three quarters of a cycle, except for 11862160 where each dip is shifted by half a cycle. Each window uses a single quarter from Q1 onward, finite positive flux, zero quality flags, and at least two points in the center and each baseline. The light curve and pixel tests have different coverage requirements.
- **11191453-timing.csv** gives Gaussian-template offsets by quarter for the flattened point-source product. We used a 0.021-day Gaussian width, free amplitude and offset, fitting within 0.078 days of each center. We withheld a quarter of both series, measured quadratic curvature from the other A quarters and fitted a separate linear baseline for the remaining B quarters after removing that curvature. We predicted the withheld B point and repeated for each quarter. Existing schedules were retained. This tests consistency retrospectively.
- **11862160-images.csv** gives fitted missing light in electrons per second and the difference in fitting cost for the two positions. Positive cost difference favors the fainter star. A value of 1 for later_sample excludes the nine initial windows. For the reported ratio we used that later subset, averaged by quarter and type, and resampled paired quarters 10,000 times.
- **9016742-ground.csv** lists target magnitude residuals minus the mean of the east (KIC 9016751) and west (KIC 9016734) comparison residuals in matched ZTF exposures. We searched within 0.00036 degrees of the target (289.904961, +45.350244), west (289.901689, +45.349560) and east (289.908381, +45.350753) positions in degrees of right ascension and declination. We used unflagged measurements with errors below 0.15 mag and a local median on other nights within 65 days where possible. Positive values indicate fading. We used barycentric exposure midpoints with windows of ±0.31 and ±0.48 days for A and B. The two comparison stars cannot exclude closer blends.
- **9016742-periods.csv** lists additional usable Kepler windows predicted by integer subdivisions of 564.1186 days. Each trial keeps the original two reference centers and assumes comparable depths. The subdivisions share data. They are not independent trials.

The five CSV files contain derived measurements. The accompanying check script (Python 3 with NumPy, run `python check_results.py` from the extracted folder) recomputes headline statistics from these products. It does not re-extract pixels or replace independent observations. The uncertainty estimates do not include every calibration, selection or blending error.

**Status** · AI-assisted, not peer reviewed. We report candidate interpretations and make no priority claim.

## Archive credits and reuse

- NASA's Kepler mission supplied the original observations. We used public products from [MAST](https://archive.stsci.edu/publishing/mission-acknowledgements) at the Space Telescope Science Institute. NASA's Science Mission Directorate funded US participation in Kepler. AURA operates STScI for NASA under contract NAS5-26555.
- We derived window measurements and timing offsets from the background light curves by Martínez-Palomera, Hedges & Dotson (2023), [Kepler Bonus](https://arxiv.org/abs/2310.17733), [KBONUS-BKG at MAST](https://doi.org/10.17909/7jbr-w430), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The derived values are our calculations. Adam Betka’s later survey of those light curves is cited separately above.
- The Samuel Oschin Telescope at Palomar supplied the [Zwicky Transient Facility observations](https://irsa.ipac.caltech.edu/Missions/ztf.html). We thank the ZTF partners and the US National Science Foundation for supporting the survey, and Caltech Optical Observatories, IPAC and the University of Washington for operations. See [Masci et al. (2019)](https://arxiv.org/abs/1902.01872) and [ZTF light curves](https://doi.org/10.26131/IRSA598). NASA funds the [NASA/IPAC Infrared Science Archive](https://irsa.ipac.caltech.edu/ack.html), operated by Caltech. We used IRSA for the photometry and ALeRCE for alert context.
- This work used public measurements from ESA's [Gaia mission](https://www.cosmos.esa.int/web/gaia) processed by the Gaia Data Processing and Analysis Consortium, supported by national agencies through the Gaia Multilateral Agreement. NASA's TESS mission provided the additional space photometry. We also used the NASA Exoplanet Archive at Caltech's IPAC and the Villanova Kepler Eclipsing Binary Catalog.

**Citation** · Kaphle, A., & EigenOrbit LLC (2026). *Photometric follow-up of three eclipsing-binary candidates in Kepler data*. Version 1.0.0. Zenodo. [DOI 10.5281/zenodo.25705750](https://doi.org/10.5281/zenodo.25705750).

**Reuse** · CC BY 4.0 covers our note and derived tables. The MIT license covers check_results.py. See [LICENSE.txt](LICENSE.txt). No source archive files are included.
