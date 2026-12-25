# KIC 4649469: the update of 25 December 2026

These scripts made the new numbers in [the note](../README.md). They are research scripts, written with AI help. Run them in one folder, with the files below in a subfolder called `data`. They need Python 3 with NumPy, SciPy, Astropy, pandas and Matplotlib.

| Order | Script | What it does |
| --- | --- | --- |
| 1 | `position.py`, then `position_result.py` | Where the dip is, quarter by quarter, with Kepler's own star shapes |
| 2 | `position_control.py` | Hides a dip in the pixels at a known place and finds it again |
| 3 | `phase.py`, `phase_checks.py` | The light between the transits, and tests with a hidden signal |
| 4 | `timing.py` | Time and depth of each transit, second eclipse at any phase |
| 5 | `host.py` | Mass, radius and distance of the two stars from their colors |
| 6 | `size_mass.py` | Size and mass limit of the object. Takes about 3 minutes on 14 cores |
| 7 | `light_level.py`, `ztf.py`, `pair.py` | Glare in the light curve, the ground telescope, the two stars as a pair, transits in 2027 |
| 8 | `false_positive.py` | TRICERATOPS |
| 9 | `figure2.py` | Figure 2 |

`outputs` holds what each script printed. `timing.csv` and `positions.csv` hold the measured values.

## Data files

- `004649469.fits`: the [Kepler Bonus light curve](https://archive.stsci.edu/hlsp/kbonus-bkg). `nb/`: light curves of neighboring stars from the same source.
- `tpf/`: the 18 long-cadence target pixel files of KIC 4649476, from [MAST](https://archive.stsci.edu/kepler/).
- `prf/`: Kepler pixel response functions for modules 7, 9, 17 and 19, output 4, from MAST.
- `esa3.txt`: Gaia DR3 stars within 45 arcseconds. `sea.csv`: the two rows of `gaiadr4.gaia_source_environment` whose parent is 2101092164353499520. Both from the [Gaia archive](https://gea.esac.esa.int/archive/).
- `mamajek.txt`: Eric Mamajek's [table of dwarf stars](https://www.pas.rochester.edu/~emamajek/EEM_dwarf_UBVIJHK_colors_Teff.txt).
- `ztf.csv`: light curves within 1.8 arcseconds, from the [Zwicky Transient Facility](https://irsa.ipac.caltech.edu/Missions/ztf.html) at IRSA.
