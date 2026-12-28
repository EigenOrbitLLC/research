# EigenOrbit Research

Star and planet candidates, new terms for number sequences, and a small correction to a physics paper. Each result comes with the data and code to check it yourself.

This is the research of [EigenOrbit LLC](https://eigenorbit.ai/), an independent software company in Texas. You can also [read the notes on our website](https://eigenorbit.ai/research/).

| Result | What it is | Where it stands |
|---|---|---|
| [**Three Kepler eclipsing-binary candidates**](kepler-three-candidates/README.md) | KIC 11191453, KIC 11862160 and KIC 9016742 | Follow-up of earlier signals. All three remain candidates. [Zenodo](https://zenodo.org/records/25705750) |
| [**KIC 4649469**](kic-4649469/README.md) | A dip in a star's light every 4.57 days | Planet candidate, not confirmed. We studied this one star down to the raw pixels, and as far as we know we were the first to put it forward. Adam Betka's automated survey had logged the signal earlier and put it on hold |
| [**KIC 5879104**](kic-5879104/README.md) | Two uneven eclipses, every 39.794 days | Candidate for two stars on a stretched orbit |
| [**No three in line**](oeis/README.md) | 638 new terms for eight OEIS sequences | Checked by independent programs. Not yet reviewed by the OEIS editors |
| [**Wormhole crossing time**](wormhole-traversal-time/README.md) | Corrected formulas for a 2026 paper, with a Lean proof | The paper's conclusions do not change |
| [**KIC 6432385**](kic-6432385/README.md) | A very faint possible dip every 35.19 days | Inconclusive |

The work is AI-assisted, and none of it has been peer reviewed.

[Read the three-candidate study](https://eigenorbit.ai/research/kepler-three-candidates/) · [Watch the film](https://eigenorbit.ai/research/kepler-three-candidates/watch/) · [Download the archived tables](https://doi.org/10.5281/zenodo.25705750)

## How to cite

The researcher behind this work is **Aaron Kaphle**, EigenOrbit LLC. Please cite the result you use:

- **Three Kepler candidates:** Kaphle, A., & EigenOrbit LLC (2026). *Photometric follow-up of three eclipsing-binary candidates in Kepler data*. Version 1.0.0. Zenodo. [DOI 10.5281/zenodo.25705750](https://doi.org/10.5281/zenodo.25705750)
- **KIC 4649469:** Kaphle, A., & EigenOrbit LLC (2026). *KIC 4649469: A transiting planet candidate with a 4.575-day period*. Zenodo. https://doi.org/10.5281/zenodo.25512036
  - [25 December 2026 update, version 1.1.0](https://doi.org/10.5281/zenodo.25622458). The dip is consistent with the catalog position. Two stars contribute light there and the object’s mass remains unmeasured.
- **KIC 5879104:** Kaphle, A., & EigenOrbit LLC (2026). *KIC 5879104: An eccentric eclipsing-binary candidate with a 39.794-day period*. Zenodo. https://doi.org/10.5281/zenodo.25443579
- **No three in line:** Kaphle, A., & EigenOrbit LLC (2026). *638 new terms for eight no-three-in-line sequences in the OEIS*. EigenOrbit Research. https://github.com/EigenOrbitLLC/research/blob/main/oeis/README.md
- **Wormhole crossing time:** Kaphle, A., & EigenOrbit LLC (2026). *A note on the traversal-time formulas in Mehulić–Prokopec, Phys. Rev. D 114, 105012 (2026)*. EigenOrbit Research. https://github.com/EigenOrbitLLC/research/blob/main/wormhole-traversal-time/README.md
- **KIC 6432385** · Kaphle, A., & EigenOrbit LLC (2026). [*KIC 6432385: an inconclusive follow-up*](https://github.com/EigenOrbitLLC/research/blob/main/kic-6432385/README.md). EigenOrbit Research.
- **Everything else:** Kaphle, A., & EigenOrbit LLC (2026). *EigenOrbit Research: data and code*. GitHub. https://github.com/EigenOrbitLLC/research

[Research citations and software archives](https://eigenorbitllc.github.io/#cite) also list [Juneli](https://eigenorbit.ai/software/nepali-voice/), our open Nepali text-to-speech model. Its code is in a [separate repository](https://github.com/EigenOrbitLLC/nepali-voice).

"Cite this repository", in the column beside this page, gives the last one in APA and BibTeX. For KIC 4649469, please also cite Adam Betka's survey. [The note says how](kic-4649469/README.md#how-to-cite).

<details>
<summary>BibTeX for the three Kepler research notes</summary>

```bibtex
@misc{kaphle2026keplerthree,
  author    = {Kaphle, Aaron and {EigenOrbit LLC}},
  title     = {Photometric follow-up of three eclipsing-binary candidates in Kepler data},
  year      = {2026},
  publisher = {Zenodo},
  version   = {1.0.0},
  doi       = {10.5281/zenodo.25705750}
}

@misc{kaphle2026kic4649469,
  author    = {Kaphle, Aaron and {EigenOrbit LLC}},
  title     = {KIC 4649469: A transiting planet candidate with a 4.575-day period},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.25512036}
}

@misc{kaphle2026kic5879104,
  author    = {Kaphle, Aaron and {EigenOrbit LLC}},
  title     = {KIC 5879104: An eccentric eclipsing-binary candidate with a 39.794-day period},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.25443579}
}
```

</details>

## Two stars that hide each other

[![Measured Kepler eclipses and later timing residuals](kic-5879104/eclipses.svg)](kic-5879104/README.md)

Kepler recorded a deep eclipse of KIC 5879104 and a shallower one just 8.49 days later. The next deep eclipse took another 31.30 days to arrive. Our fit to 24 eclipses suggests two stars in an eccentric 39.794-day orbit. Later observations from the Zwicky Transient Facility agree with the timing.

ATLAS flagged possible variability, and [Adam Betka's survey](https://github.com/adambetka2/Kepler-Bonus-Survey/blob/38edf29a221a4732ebb2dcc8e99a4bbd305ca22b/results/kbonus-20261010/compact-signals.csv.gz) logged a related signal at nearby KIC 5879107, which its automated planet search dismissed as binary-like. We found the eclipses independently. Our [24 eclipse images](kic-5879104/images.md) favor KIC 5879104 as the source of both dips. To our knowledge, ours is the first public report to identify KIC 5879104 as the likely source of both eclipses and to describe the pair as an eccentric binary. It remains a candidate.

[Read the note](kic-5879104/README.md) · [Reproduce the orbit](kic-5879104/README.md#run-the-analysis) · [Pixels and ground data](kic-5879104/methods.md) · [Earlier reports](kic-5879104/catalogs.md)

## Check a result

| Result | Command, from the top folder | Needs |
|---|---|---|
| Three Kepler candidates | `python kepler-three-candidates/check_results.py` | Python, NumPy |
| KIC 5879104 | `python kic-5879104/reproduce.py` | Python, NumPy |
| No three in line | `python evidence/verify_all.py` (about a minute) | Python |
| Wormhole crossing time | `python wormhole-traversal-time/check_traversal_time.py` | Python |
| KIC 4649469, KIC 6432385 | see their notes | Python, NumPy, Astropy and public Kepler files |

[`AGENTS.md`](AGENTS.md) holds the same in short for AI agents.

## Which EigenOrbit is this?

More than one company uses the name. This is EigenOrbit LLC, the games and software company in Texas, and it is not affiliated with the others. [More about us](https://eigenorbit.ai/about/#which-eigenorbit). We also make [UniverseOne](https://universeone.io/), a space exploration game.

## License and contact

Code is MIT-licensed (see [`LICENSE`](LICENSE)). The [three-candidate note and tables](kepler-three-candidates/LICENSE.txt) use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Our other text and data are under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), like the OEIS data they extend. Observations from other teams keep their own terms. The [KIC 5879104](kic-5879104/README.md#sources-and-acknowledgments) and [KIC 4649469](kic-4649469/README.md#sources-and-acknowledgments) notes list the credits.

If you find a mistake or know of earlier work, please write to hello@eigenorbit.ai.
