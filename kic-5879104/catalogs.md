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

The Gaia, VSX and wide ASAS-SN records with periods were checked within 0.1% of the fitted period, half, double, one-third and triple that value, plus 8.49460 and 31.29975 days. No matching period was found in those sets. We also searched the literature and public web using identifiers, coordinates, period variants and names of the surrounding stars. Exact-string searches can miss tables and unpublished material.

## Looking beyond the main binary catalogs

We searched another set of tables using the same position and a 192 arcsecond radius. The [follow-up log](data/catalog-followup.csv) gives individual query URLs and response hashes.

- The [Chen et al. ZTF periodic variables](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=J/ApJS/249/18/table2) returned two stars. They are 70.34 and 143.58 arcseconds away with periods of 1.391342 and 0.587362 days. The original ZTF measurements used for our [ground check](methods.md) are distinct from this catalog of previously identified variables.
- Neither the [Catalina periodic variables](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=J/ApJS/213/9) nor the [Christy et al. ASAS-SN g-band variables](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=J/MNRAS/519/5271) returned a record in that cone. Survey footprints and selection limits differ.
- The closest records in the Kepler rotation lists of [McQuillan et al.](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=J/ApJS/211/24) and [Reinhold et al.](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=J/A+A/678/A24) are 34.59 and 78.4 arcseconds away. We also checked the [Kepler Bonus study by Claytor & Tayar](https://arxiv.org/abs/2506.03248). Our VizieR lookup failed. We retrieved the authors’ original files from arXiv instead.
- **Kepler Bonus periods.** Neither KIC 5879104 nor KIC 5879114 appears among the 32,159 [period measurements](https://arxiv.org/src/2506.03248v1/anc/table1.csv) or on either side of the 3,224 [foreground and background pairs](https://arxiv.org/src/2506.03248v1/anc/table2.csv). We checked both KIC numbers and both Gaia DR3 identifiers. The closest period entry is KIC 5879274, 141.51 arcseconds away, with a reported period of 13.59 days. These lists target rotation and pulsations. They do not cover every possible eclipsing system. [Reproduce the comparison](rotation_check.py) with `python rotation_check.py --download` or use `--directory` with the two files above.
- We verified the source and four nearby Gaia identifiers in the main catalogs for DR3 and DR4. For those same five identifiers, the [Gaia archive](https://gea.esac.esa.int/archive/) returned no entries in either release’s two-body orbit, variability summary or rotation modulation tables. The separate Gaia DR3 variability list at VizieR returned six sources, the nearest 45.76 arcseconds away.

## A near match elsewhere in the Kepler field

We also compared both eclipse times with the periods and epochs in three full-field tables. We tested equal periods and integer multiples and divisions through eight. Two warnings led to the same binary, KIC 5286786, 1.89° away. Every fourth cycle falls near the deep minimum. The other three would put deep eclipses on ordinary starlight. The [timing comparison and 46-window test](timing-audit.md) include the alternative period, Kepler and ZTF measurements, the two excluded catalog epochs and reproducible code.

## What this check can establish

The [query log](data/catalog-checks.csv) records successful checks and unsuccessful requests separately. Rows marked unavailable contributed no negative evidence. Examples include the direct VSX API, several SIMBAD requests and early queries of the Gaia DR4 variability summary. A subsequent direct query of that summary succeeded. The VSX mirror, SIMBAD coordinate and bibliography routes, and both Gaia eclipsing-binary queries did return usable data. An earlier malformed ASAS-SN query was discarded and replaced with the validated queries above. Two supplemental VizieR queries returned errors, two returned HTTP 404, one table was unavailable and one request selected a gravitational-lens catalog in error. All six are excluded. Dynamic web pages and archive timestamps can change response hashes.

An earlier observation may still be indexed elsewhere, attached to a different source, listed at another harmonic, or shared only within an observing group. **We make no claim of priority.** Please send a citation or identifying ephemeris through the [research repository](https://github.com/EigenOrbitLLC/research) or to hello@eigenorbit.ai.
