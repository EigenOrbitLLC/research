# How we looked for an earlier orbit

**Search date 15 December 2026 UTC** · [Query log and response hashes](data/catalog-checks.csv) · [Further checks](data/catalog-followup.csv) · [Main result](README.md)

We searched for an earlier identification of an eclipsing system at this position, especially one with the same period and two unequal eclipse spacings. A variable-star flag, a stellar catalog entry and a published orbital interpretation are different levels of evidence.

## An earlier flag on the same object

[Heinze et al. (2018)](https://doi.org/10.3847/1538-3881/aae47f) list **ATO J292.7221+41.1075** in their [ATLAS catalog, table 4](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=J/AJ/156/241/table4). It is 0.03 arcseconds from the adopted position. Its class is `dubious`. The fields `fp-period` and `fp-domperiod` are blank. The initial periodogram and long-fit fields contain 1.001220 and 214.497223 days. The ATLAS team had already flagged this source for possible variability. We found no 39.794-day solution in that entry.

The underlying Kepler measurements and background light curve were already public. We used the [Kepler Bonus background product](https://doi.org/10.17909/7jbr-w430) made by Jorge Martinez-Palomera, Christina Hedges and Jessie Dotson.

## ZTF alerts on three nights

The [Fink cone search](https://api.ztf.fink-portal.org/api/v1/conesearch?ra=292.72213792&dec=41.10750132&radius=20&output-format=json) returns **ZTF22abbmgvg**, 0.332 arcseconds from KIC 5879104. Its class reads `Unknown`. A separate cross-match field reports `Fail 500`, which provides no evidence either way. The [ALeRCE position](https://api.alerce.online/ztf/v1/objects/ZTF22abbmgvg) is 0.341 arcseconds from the same star.

[Fink](https://api.ztf.fink-portal.org/api/v1/objects?objectId=ZTF22abbmgvg&output-format=json) reports three negative difference detections in the red band. [ALeRCE](https://api.alerce.online/ztf/v1/objects/ZTF22abbmgvg/detections) reports four. Two of the ALeRCE records have the same time and exposure. All three exposures are already in our [ground data](data/ztf.csv). They contribute **no extra observations** to the ground test.

| UTC date | ZTF exposure | Cycle | Hours from deep minimum | KIC 5879104 flux | Red giant flux |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2022-08-20 | 205732567 | 120 | −0.913 | 0.80551 | 1.00116 |
| 2022-09-29 | 209715300 | 121 | −0.149 | 0.78133 | 1.00200 |
| 2024-12-03 | 289310447 | 141 | +1.326 | 0.86340 | 0.98635 |

We matched the alert times to unique red exposures in [ZTF DR24](https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves?ID=728212400040091&COLLECTION=ztf_dr24&BAD_CATFLAGS_MASK=65535&FORMAT=CSV) within 0.0000001 day. We then used the barycentric midpoints in our ground table and the Kepler fit to all 24 eclipses. Each offset lies within the deep eclipse. The flux columns are normalized direct photometry, with 1 representing the usual brightness. An alert selects an unusual exposure, so this table cannot measure how often the orbit predicts a dip.

**An automated hint of eclipses.** The [ALeRCE light curve classifier](https://api.alerce.online/ztf/v1/objects/ZTF22abbmgvg/probabilities) (`LC_classifier_BHRF_forced_phot(beta)` v1.0.7) ranked CV/Nova first (0.1996), EA (an eclipsing-binary class) second (0.0946) and EB/EW eighth (0.0628). A separate image classifier ranked “bogus” first (0.5408). These are model scores. They establish neither an orbital solution nor the date the classification was first made. The [feature table](https://api.alerce.online/ztf/v1/objects/ZTF22abbmgvg/features) has null values for the multiband period and both individual band periods.

[Check the alert identification](alert_check.py) with `python alert_check.py --download`. The [eight-source log](data/alert-checks.csv) includes a Fink control field and the DR24 query. The script stops if response bytes have changed. A change may reflect an updated archive or a different ordering. See the script for the offline option.

## The earlier Kepler Bonus planet search

Adam Betka’s [Kepler Bonus Survey](https://github.com/adambetka2/Kepler-Bonus-Survey) searched for transits. The [v1 signal table](https://github.com/adambetka2/Kepler-Bonus-Survey/blob/38edf29a221a4732ebb2dcc8e99a4bbd305ca22b/results/kbonus-20261010/compact-signals.csv.gz) was public by 30 November 2026. Our [first GitHub report](https://github.com/EigenOrbitLLC/research/commit/cb44419530cb861d3e0e5a00dc50d1f553b21399) appeared on 15 December 2026 and the [Zenodo archive](https://doi.org/10.5281/zenodo.25443579) followed on 21 December. The earlier survey is evidence for a signal in this field. Its automated planet search dismissed the periodic entries below. We worked independently. The survey first appears in our search records on 20 December, five days after our report.

| Light curve | Gaia DR3 | CSV rows including header | Earlier result |
| --- | --- | --- | --- |
| KIC 5879104 | 2053560723360107264 | 13047, 97323, 98156 | 13.264593, 13.264794, 13.264734 days. The planet search rejected the transit shape. |
| KIC 5879104 | 2053560723360107264 | 13048 | A separate held event without a period. |
| KIC 5879107 | 2053560723360108672 | 13049 | 39.792689525 days. The automatic [orbital test](https://github.com/adambetka2/Kepler-Bonus-Survey/blob/38edf29a221a4732ebb2dcc8e99a4bbd305ca22b/pipeline/vetting/vetting_triage.py#L200-L250) returned EB_LIKE_ORBITAL_EVIDENCE. |
| Nearby Gaia source | 2053560723355830400 | 98152 | 13.264859 days. The planet search rejected the transit shape. |

KIC 5879107 lies about 6.7 arcseconds away. Its reported period is within 2.4 minutes of our 39.79435-day fit. The short periods are close to one third of that fit. The earlier table gives no individual eclipse epochs for these entries, so the overlap is likely but cannot be proved from the table alone. A rejected planet candidate can still be evidence of stellar eclipses.

Our [24 difference images](images.md) favor KIC 5879104 among the catalog positions tested. We measured the two intervals, 8.4946 and 31.2998 days, and fitted an eccentricity near 0.48. This AI-assisted candidate interpretation has not been peer reviewed. A closer blend remains possible. We found no earlier public account combining those measurements with this source assignment in the records checked through 21 December 2026. To our knowledge, ours is the first public report to identify KIC 5879104 as the likely source of both eclipses and to describe the pair as an eccentric binary.

## Names and positions

| Identifier | Value |
| --- | --- |
| Position used for cone searches | 292.72213792°, +41.10750132° |
| Kepler Input Catalog | 5879104 |
| Gaia DR3 | 2053560723360107264 |
| TESS Input Catalog | 137759612 |
| 2MASS | J19305331+4106272 |
| ATLAS | J292.7221+41.1075 |
| ATLAS table 4 object ID | 157322927221409641 |
| Kepler target whose stamp contains the candidate | KIC 5879114, TIC 137759599, Gaia DR3 2053560826439325440 |
| ZTF alert object | ZTF22abbmgvg |
| ZTF DR24 light-curve object IDs | 1766203300034735, 1766103300004989, 728212400040091, 728112400031625 |

We checked both the background source and nearby entries because a reported variable may inherit the name of a brighter target in the same pixels. The closest SIMBAD entry was the red giant UCAC4 656-073827 at 12.88 arcseconds, also identified as KIC 5879114. A review of the titles of its 11 indexed papers turned up work on red giants, oscillations and stellar parameters. None of the titles identified this eclipse pair.

## Positions at the same epoch

The [Gaia DR4 catalog](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_main_source_catalogue/ssec_dm_gaia_source.html) gives both directions at J2017.5. The angular separation between these directions is **12.6871 arcseconds**.

| Star | Gaia DR4 source | Right ascension (°) | Declination (°) |
| --- | --- | ---: | ---: |
| KIC 5879104 | 2053560723360107264 | 292.722137923 | +41.107501318 |
| KIC 5879114 | 2053560826439325440 | 292.724656048 | +41.110471199 |

**Correction to the summary, 15 December 2026.** The earlier figure of 12.88 arcseconds was the distance from the search center to the nearest SIMBAD record. The returned position for UCAC4 656-073827 was 292.724705314°, +41.110510728°. That catalog lookup remains in the [query log](data/catalog-checks.csv). The [pixel fits](methods.md) already used Gaia positions adjusted for proper motion at each observing date. This change to the summary leaves the measurements and the orbit unchanged.

## Binary and variability lists

| Check | Result |
| --- | --- |
| [Kepler Eclipsing Binary Catalog](https://keplerebs.villanova.edu/overview/?k=005879104) and [TESS EB Catalog](https://tessebs.villanova.edu/0137759612) | Explicit absence messages for the source, seven additional KIC identifiers and five additional TIC identifiers. Known controls KIC 3957477 and TIC 91961 returned entries. |
| [Kirk et al. (2016)](https://doi.org/10.3847/0004-6256/151/3/68) | Closest catalog binary 226.82 arcseconds away, period about 0.355 days. |
| [Abdul-Masih et al. (2016)](https://doi.org/10.3847/0004-6256/151/4/101) | None of the eight identifiers in either the false-positive or reassigned source columns of all 285 records. Also checked the [re-extracted light curves](https://keplerebs.villanova.edu/indirect). |
| [Prša et al. TESS catalog](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=J/ApJS/258/16) | No row within 180 arcseconds. |
| [Kostov et al. (2025), TESS Ten Thousand](https://doi.org/10.3847/1538-4365/ade2d8) | Checked [tables 2, 3 and 4](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=J/ApJS/279/50) by TIC and sky position, including unvetted targets. One row within 180 arcseconds, a different TIC at 169.206 arcseconds. An exact-position control recovered that same row. |
| [Gaia DR3 and DR4](https://gea.esac.esa.int/archive/) eclipsing-binary tables | Six rows per release in a 0.16° radius. The nearest EB is 45.8 arcseconds away, Gaia DR3 2053560826435103360. Its quoted frequencies imply 3.422317 and 6.843475 days. |
| [AAVSO VSX via VizieR](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=B/vsx/vsx) | 12 records within 210 arcseconds. The closest corresponds to the same 3.42-day neighbor. |
| [GCVS and NSV](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=B/gcvs) | No match within 180 arcseconds. |
| [ASAS-SN variables](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=II/366/catv2021) | No row within 180 arcseconds. We verified the table name, ran a second rectangular query and expanded to 1,200 arcseconds. The closest of 17 records was 393.69 arcseconds away. |

The Gaia and wide ASAS-SN records and the VSX entries within 210 arcseconds with periods were checked within 0.1% of the fitted period, half, double, one-third and triple that value, plus 8.49460 and 31.29975 days. No matching period was found in those sets. A wider VSX comparison later found a similar rotation period at 572.48 arcseconds, discussed below. We also searched the literature and public web using identifiers, coordinates, period variants and names of the surrounding stars. Exact-string searches can miss tables and unpublished material.

## Looking beyond the main binary catalogs

We searched another set of tables using the same position and a 192 arcsecond radius. The [follow-up log](data/catalog-followup.csv) gives individual query URLs and response hashes.

- The [Chen et al. ZTF periodic variables](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=J/ApJS/249/18/table2) returned two stars. They are 70.34 and 143.58 arcseconds away with periods of 1.391342 and 0.587362 days. The original ZTF measurements used for our [ground check](methods.md) are distinct from this catalog of previously identified variables.
- Neither the [Catalina periodic variables](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=J/ApJS/213/9) nor the [Christy et al. ASAS-SN g-band variables](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=J/MNRAS/519/5271) returned a record in that cone. Survey footprints and selection limits differ.
- The closest records in the Kepler rotation lists of [McQuillan et al.](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=J/ApJS/211/24) and [Reinhold et al.](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=J/A+A/678/A24) are 34.59 and 78.4 arcseconds away. We also checked the [Kepler Bonus study by Claytor & Tayar](https://arxiv.org/abs/2506.03248). Our VizieR lookup failed. We retrieved the authors’ original files from arXiv instead.
- **Kepler Bonus periods.** Neither KIC 5879104 nor KIC 5879114 appears among the 32,159 [period measurements](https://arxiv.org/src/2506.03248v1/anc/table1.csv) or on either side of the 3,224 [foreground and background pairs](https://arxiv.org/src/2506.03248v1/anc/table2.csv). We checked both KIC numbers and both Gaia DR3 identifiers. The closest period entry is KIC 5879274, 141.51 arcseconds away, with a reported period of 13.59 days. These lists target rotation and pulsations. They do not cover every possible eclipsing system. [Reproduce the comparison](rotation_check.py) with `python rotation_check.py --download` or use `--directory` with the two files above.
- We verified the source and four nearby Gaia identifiers in the main catalogs for DR3 and DR4. For those same five identifiers, the [Gaia archive](https://gea.esac.esa.int/archive/) returned no entries in either release’s two-body orbit, variability summary or rotation modulation tables. The separate Gaia DR3 variability list at VizieR returned six sources, the nearest 45.76 arcseconds away.

## A near match elsewhere in the Kepler field

We also compared both eclipse times with the periods and epochs in three full-field tables. We tested equal periods and integer multiples and divisions through eight. Two warnings led to the same binary, KIC 5286786, 1.89° away. Every fourth cycle falls near the deep minimum. The other three would put deep eclipses on ordinary starlight. The [timing comparison and 46-window test](timing-audit.md) include the alternative period, Kepler and ZTF measurements, the two excluded catalog epochs and reproducible code.

## A wider search after the TESS check

We repeated the comparison by position and source ID after [testing the Kepler orbit with TESS](tess.md). The [additional query log](data/tess-catalogs.csv) gives the requests, hashes, exclusions and controls for this step. The two identifiers were TIC 137759612 and TIC 137759599, or their corresponding Gaia IDs. We tested the measured period, half and twice that period with a relative tolerance of 0.1%. We examined positions within 0.16° of KIC 5879104 separately from similar periods elsewhere.

| Source | Coverage and result on 15 December 2026 |
|---|---|
| [NASA Exoplanet Archive TOI](https://exoplanetarchive.ipac.caltech.edu/docs/API_TOI_columns.html) | 8,183 entries for 7,841 distinct TIC IDs. Neither target. Four close periods elsewhere. The one nearby entry is TOI 4446.01 at 0.12163° with a 2.45524-day period. 109 entries lack periods. |
| [ExoFOP community list](https://exofop.ipac.caltech.edu/tess/json/ctois.csv) | 5,139 entries for 4,936 TIC IDs. Neither target. The closest is 1.396° away. The only close period is 38.45° away. There are 869 blank and 67 zero periods. The list rounds periods. |
| [HEASARC mirror of AAVSO VSX](https://heasarc.gsfc.nasa.gov/W3Browse/all/aavsovsx.html) | All 58 entries returned in the wider cone, with 13 missing periods. No direct match to either star. The nearest variable has a 3.42232-day period. There is one wider-field half-period warning, investigated below. This mirror uses the same underlying list as the narrower VizieR search. Its published update date was 18 October 2026. |
| [Russell, AS-049](https://doi.org/10.5281/zenodo.25089233) | Neither Gaia identifier occurs among the 179 distinct IDs in [table 7](https://github.com/slopdealer/space-dealer-dr4-grey-occultation-giant-and-long-period-ebs/blob/main/tables/table7_prior_art_per_star.csv). This includes all 105 entries in table 2 and all 19 corrections in table 3. |

The TOI count agreed with a separate total query. A rectangular query reproduced the nearby TOI. The community list agreed in ID and position for four rows retrieved through three individual queries. Another example ID returned only a header and was excluded. The first HEASARC requests in CSV were rejected and we used the successful VOTable responses with an independent count. The TOI and community lists can overlap.

[AS-049](https://slopdealer.com/research/papers/as-049/) describes a broader audit of 3,013 candidates. We could compare the 179 published per-star IDs. Table 7 has no coordinates. We also checked the positions and periods in tables 2 and 3. Their nearest entries are 2.978° and 3.875° away. A listed 19.898308-day period at 4.893° was revised to 23.725645 days there. One table 2 period is blank. We cannot exclude an unlisted target in the broader audit.

### KIC 5962714 has a similar rotation period

The 0.16° search turned up VSX 529844 at 572.48 arcseconds. [McQuillan, Mazeh & Aigrain (2014)](https://arxiv.org/abs/1402.5694) give **19.887 ± 0.064 days** for stellar rotation in [table 1, record 13746](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=J/ApJS/211/24/table1). That range includes half our period. The VSX entry lists no eclipse epoch. We used sky position and the light curves to distinguish the two.

At the 11 predicted centers in Kepler quarters 2 and 14, we fit the same signed templates and local linear baselines to the standard and pipeline-corrected aperture flux of KIC 5962714. We required five samples beyond one template width on each side, at least five overlapping the template and at least 70% of the expected template area. One event had just three samples on the right and was excluded. The largest loss in ten usable windows was 0.043% in the standard aperture and 0.031% in the corrected aperture, far smaller than either of the two eclipses at the faint star. The [individual measurements](data/rotation-windows.csv) and [FITS check](tess_fits.py) include the skipped window. This is a separate star with a reported rotation period. We found no earlier identification of these two eclipses in that entry.

## Testing original and corrected binary catalogs

We repeated the identification for both KIC 5879104 and nearby KIC 5879114 with the machine-readable tables listed below. We found no direct identifier match or position within one arcminute of either source. For each table with periods, we also checked entries within one degree for the 39.794352362-day clock and its integer multiples and divisors through eight. We used a 0.2% relative tolerance and found no matches. An approximate period match would trigger further work on the timings and position.

| Table | Entries | Closest to KIC 5879104 | Closest to KIC 5879114 |
| --- | ---: | ---: | ---: |
| [Liu et al., original](https://doi.org/10.3847/1538-4365/ae6eee) | 20,196 | 455″ | 448″ |
| [Liu et al., correction](https://doi.org/10.3847/1538-4365/aebf96) | 18,290 | 853″ | 865″ |
| [Oddo et al., original](https://doi.org/10.3847/1538-4357/ae0c0f) | 1,292 | 8,890″ | 8,883″ |
| [Oddo et al., correction](https://doi.org/10.3847/1538-4357/ae82f4) | 1,291 | 8,890″ | 8,883″ |
| [Spectroscopic systems](https://zenodo.org/records/23944330) | 280 | 2,934″ | 2,923″ |
| [Bienias et al., Kepler short-period binaries](https://vizier.cfa.harvard.edu/cgi-bin/VizieR-3?-source=J%2FApJS%2F256%2F11%2Ftable4) | 547 | 719″ | 721″ |

These checks overlap substantially. **Do not add the row counts.** We compared both versions of each revised catalog so a removed entry could still be recognized. The Liu revision drops 1,906 identifiers and changes 316 periods and 312 epochs among entries present in both versions. In the original Oddo tables, TIC 354051137 appears twice with the same timing. We matched periods to the revised positions by TIC identifier. Treat the original positions as historical only. We also checked the 345 component rows associated with the spectroscopic compilation by identifier and position. They supply no additional orbital periods. The Bienias search included 684 populated Gaia candidate fields as well as KIC IDs and catalog positions.

[Exact source versions](data/period-sources.csv) · [Results for each star](data/period-matches.csv) · [Reproduction code](prior_tables.py)

Run `python prior_tables.py --download --output comparison.csv`, or replace `--download` with `--directory path/to/files` and use the filenames in the source list. The standard-library reader checks the downloaded table digests. For VizieR it removes comment lines, blank lines and trailing whitespace before comparing the hash, since the server changes the header. Compare the result to the bundled table. Failure to retrieve the same inputs leaves that comparison unresolved.

We also searched the literature and the public web under both KICs, both TICs, the Gaia IDs and the 2MASS, ATLAS and ZTF designations above. The searches included the rounded period and nearby multiples and divisors. The earlier variability flag and alert classifications remain relevant. We found no independent public report of this paired eclipse clock in those searches.

## What this check can establish

The [query log](data/catalog-checks.csv) records successful checks and unsuccessful requests separately. Rows marked unavailable contributed no negative evidence. Examples include the direct VSX API, several SIMBAD requests and early queries of the Gaia DR4 variability summary. A subsequent direct query of that summary succeeded. The VSX mirror, SIMBAD coordinate and bibliography routes, and both Gaia eclipsing-binary queries did return usable data. An earlier malformed ASAS-SN query was discarded and replaced with the validated queries above. Two supplemental VizieR queries returned errors, two returned HTTP 404, one table was unavailable and one request selected a gravitational-lens catalog in error. All six are excluded. Dynamic web pages and archive timestamps can change response hashes.

Two additional searches remain open. We could not check the object-level period results of [ZVAR DR1](https://arxiv.org/abs/2611.16166) through its authenticated [archive interface](https://api.zvar.caltech.edu/imdiff/docs). The [catsHTM distribution](https://euler1.weizmann.ac.il/catsHTM/) for the [earlier ZTF variability survey](https://arxiv.org/abs/2007.01537) was also unavailable to us. We count neither archive as a negative match. The [Gaia detector check](gaia.md) adds a test of the proposed timing. It cannot establish who first found the orbit.

An earlier observation may still be indexed elsewhere, attached to a different source, listed at another harmonic, or shared only within an observing group. **Our statement of being first covers only the records listed here.** Please send a citation or identifying ephemeris through the [research repository](https://github.com/EigenOrbitLLC/research) or to hello@eigenorbit.ai.
