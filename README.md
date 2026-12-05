# PANORAMA — Package for the ANalysis Of RApidly rotating MAssive stars

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT + citation](https://img.shields.io/badge/License-MIT%20%2B%20citation-yellow.svg)](LICENSE)

**PANORAMA** (*Package for the ANalysis Of RApidly rotating MAssive stars*) is a Python framework for the physical and spectroscopic analysis of rotating massive stars.

It integrates the tools required along the full analysis chain in a single, consistent environment. This chain extends from the planning of the observations, through the handling and measurement of the spectra, to the physical modeling of the rotating star and the preparation of the results for publication.

---
<br>

## Table of Contents
- [1. Scientific Context](#1-scientific-context)
- [2. Installation](#2-installation)
- [3. Quick Start](#3-quick-start)
- [4. Modules](#4-modules)
- [5. Repository Structure](#5-repository-structure)
- [6. Tutorials](#6-tutorials)
- [7. Versions](#7-versions)
  - [7.1. Version v1.](#71-version-v1)
- [8. Contributing and Code Conventions](#8-contributing-and-code-conventions)
- [9. How to Cite](#9-how-to-cite)
- [10. License](#10-license)
  - [10.1. Summary](#101-summary)
  - [10.2. Citation Requirement](#102-citation-requirement)
- [11. AI Usage Disclaimer](#11-ai-usage-disclaimer)
- [12. Authors and Contact](#12-authors-and-contact)
- [13. Project Links](#13-project-links)

---
<br>

## 1. Scientific Context

Massive stars frequently rotate rapidly and have a high multiplicity fraction. Rotation distorts the star from spherical symmetry and introduces a latitudinal dependence of the surface temperature and gravity. In addition, it broadens and modifies the profiles of the spectral lines. Consequently, standard 1D, non-rotating approaches are often insufficient to interpret the observables of these stars.

**PANORAMA** addresses these challenges with a modular design. Each module covers one stage or area of the analysis: observations, spectra, line measurements, stellar physics and publication. All modules share the same conventions, so that they can be combined freely. The package is suited both to the analysis of a single object and to large observing campaigns.

The modules currently available are listed in [Section 4](#4-modules).

---
<br>

## 2. Installation

### Requirements
PANORAMA requires **Python 3.10 or later**, and it has been developed and tested on Linux. Its third-party dependencies and their minimum versions are declared in [`pyproject.toml`](pyproject.toml), and `pip` installs them automatically. Module-specific dependencies are described in the *Dependencies* section of each module README.

### Install
```bash
git clone https://github.com/DGalanDieguez/PANORAMA
cd PANORAMA
pip install -e .            # Editable installation (recommended): code changes take effect without reinstalling
```

A regular, non-editable installation uses `pip install .` instead. The tutorials require the optional dependencies JupyterLab and PyQt6, which are installed with `pip install -e ".[tutorials]"` (see [Section 6](#6-tutorials)).

> **Note:** PANORAMA is installed from this repository. The name `panorama` on PyPI belongs to an unrelated project. Therefore, `pip install panorama` does **not** install this package.

### Verification
```bash
python -c "import panorama; print(panorama.__version__); panorama.functions()"
```

If the installation is successful, this command prints the version and the list of public functions, grouped by module.

---
<br>

## 3. Quick Start

All public functions of every module are accessible directly at the package level:

```python
import panorama

panorama.functions()              # All public functions, grouped by module
panorama.functions("<module>")    # Public functions of a single module (e.g. "obs")
help(panorama.<function>)         # Full documentation of a function (e.g. panorama.visibility)

from panorama import <function>   # Import a function directly
```

PANORAMA prints a short startup message when it is imported. The environment variable `PANORAMA_QUIET=1` silences this message (e.g. in scripts or batch jobs).

In a terminal and in Jupyter, PANORAMA colors its own output: its printed messages, its warnings (shown as `PANORAMA_UserWarning` and `PANORAMA_RuntimeWarning`) and the last line of the tracebacks of its errors. The warnings and errors of other packages keep their format, and no colors are written to files or redirected output. The environment variables `NO_COLOR` (any non-empty value) or `PANORAMA_COLOR=0` disable the colors (see [Section 2.18 of the conventions](READMEs/conventions_README.md#218-terminal-output)).

Each module has a tutorial that explains, through worked examples, every function, the underlying physics and the interpretation of the results (see [Tutorials](#6-tutorials)).

---
<br>

## 4. Modules

Each module has its own README in [`READMEs/`](READMEs). All module READMEs follow the same structure: overview, function summary and reference, dependencies, internal structure, tutorial and references.

| Module | Description | Status | Documentation |
|---|---|:---:|---|
| `fitline` | Spectral-line profile fitting | 🚧 | — |
| `obs` | Observation planning, timing and logging | ✅ | [obs_README.md](READMEs/obs_README.md) |
| `prismas` | Model-atmosphere handling for PRISMAS and SPAMMS | ✅ | [prismas_README.md](READMEs/prismas_README.md) |
| `pyiacob_broad` | Line-broadening analysis (*v* sin *i* and macroturbulence) with the IACOB-BROAD method | 🚧 | — |
| `rot` | Physics and modeling of rapidly rotating stars | 🚧 | — |
| `sii` | Stellar intensity interferometry tools | 🚧 | — |
| `spec` | Input/output, visualization, cleaning and normalization of observed spectra | ✅ | [spec_README.md](READMEs/spec_README.md) |
| `specblur` | Signal-to-noise estimation and spectral degradation | 🚧 | — |
| `tex` | Manuscript, bibliography, catalog and figure tools | ✅ | [tex_README.md](READMEs/tex_README.md) |
| `units` | Unit conversions and derived stellar parameters | ✅ | [units_README.md](READMEs/units_README.md) |

**Development Status:** ✅ *Stable*: available and documented; no major changes are expected&nbsp;&nbsp;|&nbsp;&nbsp;🚧 *Under Development*: not publicly available; access can be requested from the authors

---
<br>

## 5. Repository Structure

```text
PANORAMA/
├── pyproject.toml                  # Build configuration, metadata and dependencies
├── README.md                       # This file
├── LICENSE                         # MIT License with a citation requirement
├── CITATION.cff                    # Citation metadata (GitHub "Cite this repository")
├── .gitignore
├── Dev/                            # Local development folder (not tracked by git; see Section 8)
├── READMEs/
│   ├── <module>_README.md          # Documentation of each module
│   ├── BinarAlt_UserGuide.pdf      # User guide for BinarAlt
│   └── conventions_README.md       # How to add a module and code conventions
├── Tutorials/
│   ├── <module>_tutorial.ipynb     # Jupyter notebook explaining each module (physics, usage, examples)
│   └── data_and_results/
│       └── <module>/
│           ├── data/               # Example input data used by each tutorial
│           └── results/            # Outputs written by each tutorial (not tracked by git)
└── src/
    └── panorama/
        ├── __init__.py             # Detects every module and exposes its public functions
        ├── <module>.py             # User-facing functions of each module
        └── support/
            ├── <module>/           # Internal code and data files of each module
            └── package/            # Internal helpers of __init__.py
```

Every module follows the same pattern, so that its files can be located from its name alone:

| Path | Content |
|---|---|
| `src/panorama/<module>.py` | Public (user-facing) functions. |
| `src/panorama/support/<module>/` | Internal helpers and data files, including every private function and class of the module. |
| `READMEs/<module>_README.md` | Documentation. |
| `Tutorials/<module>_tutorial.ipynb` | Tutorial: physical background, usage, worked examples and interpretation of every function, as a Jupyter notebook. |
| `Tutorials/data_and_results/<module>/data/` | Example input data of the tutorial. |
| `Tutorials/data_and_results/<module>/results/` | Outputs of the tutorial. |

---
<br>

## 6. Tutorials

The Jupyter notebooks `Tutorials/<module>_tutorial.ipynb` explain every public function of each module. Each notebook has one section per group of functions and one subsection per function, and inverse pairs (e.g. `wl2kmps` / `kmps2wl`) share a subsection. Each function is presented in four steps:

1. **Physical background:** the physics behind the function (for instrumental tools, its scientific context), with its equations, assumptions and limits of validity.
2. **Usage:** the arguments that matter, their units and the typical workflow.
3. **Example:** a worked example with realistic data for massive stars, with explanatory figures where they help.
4. **Interpretation:** what the results mean and which conclusions can be drawn from them.

Each tutorial ends with the references cited in it. The tutorials show the typical use of the functions, whereas particular cases and input checks are documented in the *Notes* of the docstrings and in the module READMEs.

| Module | Tutorial |
|---|---|
| `obs` | [`obs_tutorial.ipynb`](Tutorials/obs_tutorial.ipynb) |
| `prismas` | [`prismas_tutorial.ipynb`](Tutorials/prismas_tutorial.ipynb) |
| `spec` | [`spec_tutorial.ipynb`](Tutorials/spec_tutorial.ipynb) |
| `tex` | [`tex_tutorial.ipynb`](Tutorials/tex_tutorial.ipynb) |
| `units` | [`units_tutorial.ipynb`](Tutorials/units_tutorial.ipynb) |

The notebooks are distributed in executed form, so that they can be read directly on GitHub. The `tutorials` extra installs the optional dependencies JupyterLab and PyQt6, the latter for the interactive Matplotlib windows. The notebooks must be opened from `Tutorials/`, because their paths are relative to that folder:

```bash
pip install -e ".[tutorials]"     # PANORAMA + JupyterLab and PyQt6 (tutorial extras)
cd Tutorials
jupyter lab                       # Or: jupyter notebook
```

Some notebooks require additional resources, such as internet access. If these resources are unavailable, the examples that depend on them print `Skipped: ...`, and the rest of the notebook still runs. The first cell of each notebook and the *Tutorial* section of the corresponding module README state these requirements. Input data and outputs are stored in `Tutorials/data_and_results/<module>/`.

---
<br>

## 7. Versions

| Version | Date | Title | Description |
|---|---|---|---|
| [`v1.2.4`](#717-v124--terminal-colors-and-development-folder) | 2026-12-05 | Terminal Colors and Development Folder | Colored output of PANORAMA in terminals and Jupyter, and a local development folder activated with `panorama.activate_dev()`. |
| [`v1.2.3`](#716-v123--tutorials) | 2026-11-27 | Tutorials | The demo notebooks become tutorials that explain every public function, the physics behind it and how to interpret its results. |
| [`v1.2.2`](#715-v122--calar-alto-weather-and-horizon-dip) | 2026-11-09 | Calar Alto Weather and Horizon Dip | Live weather and seeing of the Calar Alto Observatory in BinarAlt, sunset and sunrise with the dip of the horizon at the elevation of the observatory, and BinarAlt exposures scheduled in dark time by default. |
| [`v1.2.1`](#714-v121--spamms-grid-check-outputs) | 2026-10-29 | SPAMMS Grid Check Outputs | New output files and figure of `needed_models`, BSTAR2006 models at 28000 K in the TLUSTY catalog, SPAMMS run on every allocated core and subgrid tags in `rename_tars`. |
| [`v1.2.0`](#713-v120--prismas-module) | 2026-10-26 | PRISMAS Module | New `prismas` module: model-atmosphere selection, SPAMMS grid checks and renaming of PRISMAS archives. |
| [`v1.0.1`](#712-v101--binaralt-weather-alarms) | 2026-10-24 | BinarAlt Weather Alarms | Weather-limit alarms in BinarAlt, bug fixes and updated user guide. |
| [`v1.0.0`](#711-v100--initial-release) | 2026-10-21 | Initial Release | First public release of PANORAMA. |

<br>

## 7.1. Version v1.
### 7.1.1. v1.0.0 — Initial Release
*Released on 2026-10-21.*

First public release of PANORAMA, a Python package for the spectroscopic analysis of massive stars.

Included modules:
* `obs`: observation planning and target visibility tools.
* `spec`: spectrum reading, writing, cleaning, normalization and line analysis.
* `tex`: manuscript, bibliography, catalog (VizieR, SIMBAD) and A&A figure utilities.
* `units`: unit and parameter validation helpers.

Each module includes its README and an executed Jupyter demo notebook (renamed tutorial in v1.2.3).


### 7.1.2. v1.0.1 — BinarAlt Weather Alarms
*Released on 2026-10-24.*

Changes in the `obs` module (`binaralt`):
* New alarms that warn the user when the weather limits are exceeded.
* Several bug fixes.
* Updated user guide ([`READMEs/BinarAlt_UserGuide.pdf`](READMEs/BinarAlt_UserGuide.pdf)).


### 7.1.3. v1.2.0 — PRISMAS Module
*Released on 2026-10-26.*

New module `prismas` ([`READMEs/prismas_README.md`](READMEs/prismas_README.md)) for the preparation and post-processing of PRISMAS runs. PRISMAS is the code that computes grids of synthetic spectra from model atmospheres for SPAMMS ([GitHub repository](https://github.com/DGalanDieguez/PRISMAS)). The module provides:
* `find_models`: selection of the model atmospheres of a grid (Kurucz-Castelli `'KC'`, Kurucz-Mészáros `'KM'` and TLUSTY OSTAR2002/BSTAR2006 `'T'`) by single values, lists or ranges of *T*<sub>eff</sub>, log *g*, metallicity, [α/M] and [C/M], from the model catalogs distributed with PANORAMA (`src/panorama/support/prismas/models_grids/`). The model names can be written to a file (e.g. for an HTCondor submission), and the model files can be located in a local copy of the grid and copied from it.
* `needed_models`: SPAMMS grid check (`-c`) for one or several input files. It provides the grid entries needed, the model atmospheres that PRISMAS can compute, the entries outside the grid, the output files and a figure of the needed entries on the grid nodes.
* `rename_tars`: parallel renaming of the archives produced by PRISMAS in HPC mode to the names of modes 0 / 1, optionally including their inner folder and files, with a dry-run mode.
* New required dependency `isal` (ISA-L bindings), used by `rename_tars` for fast gzip compression and decompression of the archives.
* New README and executed demo notebook (now [`Tutorials/prismas_tutorial.ipynb`](Tutorials/prismas_tutorial.ipynb)).

Other changes:
* Internal validation helpers of `obs` and `spec`: their own arguments now give the same error messages as in the rest of the package (the name and description of the argument being checked), and empty texts are rejected.
* Internal docstrings and comments updated to list every module that reuses the shared helpers of `tex`, `units`, `obs` and `spec`.


### 7.1.4. v1.2.1 — SPAMMS Grid Check Outputs
*Released on 2026-10-29.*

Changes in the `prismas` module (`needed_models`):
* The list of model atmospheres to compute with PRISMAS is now written to `<output_name>_<grid>_tocompute.dat` (formerly `_needed.dat`), and the returned key `'needed_file'` is renamed to `'tocompute_file'`.
* `<output_name>_<grid>_missing.dat` now lists every grid entry needed by SPAMMS, whereas it formerly listed only those inside the grid. For each entry, the file gives its model atmosphere if the entry is inside the grid, `-` if it is outside the grid, and `dummy` for the dummy entries (disk patches). The dummy entries are still neither plotted nor computed. The entries are sorted by increasing *T*<sub>eff</sub> (then log *g*, composition and microturbulence) instead of alphabetically.
* The SPAMMS grid check (`-c`) now runs on every core allocated to the process instead of on a fixed number of cores. These are all the cores of the computer, or only those assigned to the job by HTCondor / Slurm.
* Larger grid figure (6.69 × 4.8 in): larger grid nodes, needed entries drawn above them, entries outside the grid shown as circled red crosses, and the legend placed above the axes.

Changes in the `prismas` module (TLUSTY grid, `'T'`):
* The selection catalog `T_OSTAR02+BSTAR06models.dat` now includes the BSTAR2006 models at 28000 K. In the overlap of both subgrids (27500-30000 K), the OSTAR2002 models are used. The exception is the range 27000 K < *T*<sub>eff</sub> < 27500 K, which is interpolated between the BSTAR2006 models at 27000 and 28000 K, so that models of different subgrids are never mixed.
* New section *TLUSTY subgrids and their overlap* in the [`prismas` README](READMEs/prismas_README.md#tlusty-subgrids-and-their-overlap), which explains the subgrid used at each temperature.

Changes in the `prismas` module (`rename_tars`):
* TLUSTY archives of different subgrids with the same *T*<sub>eff</sub>, log *g* and Z / Z<sub>☉</sub> (e.g. `G30000g300v10` and `BG30000g300v2`) would receive the same name. Both archives are now kept, a warning is issued, and the subgrid tag is appended to each name (`..._OSTAR02.tar.gz` and `..._BSTAR06.tar.gz`). Previously, only the first archive in alphabetical order (the BSTAR2006 archive) was renamed, and the other was skipped. Archives with a subgrid tag are recognized as already renamed (`'done'`) in later runs.

Other changes:
* Legend of the grid figure built from paired symbols and labels.
* `prismas` README and demo notebook updated to the new file names, keys, catalog and subgrid tags. The demo now runs the SPAMMS grid check with a *mock* SPAMMS script when no SPAMMS installation is available.
* Module READMEs: new **Inputs:** label before the parameter table of every function.
* `tex` tutorial: the expected query warnings are captured and printed without internal paths.


### 7.1.5. v1.2.2 — Calar Alto Weather and Horizon Dip
*Released on 2026-11-09.*

Changes in the `obs` module (`night_info`, `visibility`):
* Sunset and sunrise now take into account the dip of the horizon at the elevation *h* of the observatory. At these instants, the center of the Sun is at −(0.833 + 0.0293 √*h*)° (*h* in meters) instead of −0.833° (sea level). At the Roque de los Muchachos (ORM) and Teide (OT) observatories (*h* ≈ 2400 m), the Sun therefore sets at −2.27°, about 7 min later than before, and rises about 7 min earlier. As a consequence, `'sunset'`, `'sunrise'` and `'night_hours'` change accordingly, and so does the time grid of `visibility`, which runs from sunset to sunrise.
* The twilights (−6°, −12° and −18°), the dark time, and the observable windows and hours of the targets remain unchanged. The reason is that the twilights depend on the depth of the Sun below the local horizontal plane, not on the visible horizon (see the *Notes* of `night_info`).

Changes in the `obs` module (`binaralt`):
* Live weather for the Calar Alto Observatory (`"CAHA"`). BinarAlt reads the temperature, humidity, wind speed and direction, rain and dust of the automatic weather station, and the seeing of the RoboDIMM monitor, from the data of the [Seeing and Extinction Monitor](https://www.caha.es/instruments/seeing-and-extinction-monitor) page. The weather limits, box alerts and alarm also apply to this observatory.
* Every weather reading is shown with its unit, and the GTC temperature now uses the degree sign (°C). The precipitation is always shown as `True` or `False`, whether the station gives a yes/no state or a rain amount. A rain amount is shown as `False` only if it is 0 (e.g. `0.0 mm`).
* The default *Sunset / Sunrise altitude* is computed from the elevation of the selected observatory, with the same definition as `night_info` (e.g. −2.27° at the ORM and the OT). It is recomputed when the observatory or its elevation changes.
* By default, exposures are now scheduled in dark time, between the evening and morning astronomical twilights, instead of between sunset and sunrise. This is the same criterion as that of the observable time of `panorama.obs`.

Other changes:
* `obs` README and BinarAlt user guide ([`READMEs/BinarAlt_UserGuide.pdf`](READMEs/BinarAlt_UserGuide.pdf)) updated with the Calar Alto weather station, the new definition of sunset and sunrise and the new scheduling defaults.


### 7.1.6. v1.2.3 — Tutorials
*Released on 2026-11-27.*

The demo notebooks become tutorials (`Tutorials/<module>_tutorial.ipynb`, formerly `Demos/<module>_demo.ipynb`), which explain every public function of each module instead of only running it:
* One section per group of functions and one subsection per function, with inverse pairs (e.g. `wl2kmps` / `kmps2wl`) sharing a subsection. Each subsection has four blocks: *Physical background* (equations, assumptions and limits of validity, or *Background* with the scientific context for the instrumental tools), *Usage*, *Example* and *Interpretation* of the results.
* Explanatory figures made in the notebooks (e.g. the error of the non-relativistic Doppler formula).
* Each tutorial ends with the references cited in it, in A&A format.
* The tutorials show the typical use of the functions, whereas the particular cases and input checks are documented in the *Notes* of the docstrings and in the module READMEs.

Changes in the `obs` module (`periodic_event`, `obs_phase`, `obs_phase_night`):
* BREAKING: new optional argument `bjd0` (reference epoch as a BJD<sub>TDB</sub>), placed before `hjd0` and `jd0`. Calls that passed `hjd0`, `jd0` or the following arguments by position must now pass them by name. The priority is `bjd0` > `hjd0` > `jd0`, and a warning is issued if several are given.
* Fixed: the same reference epoch gave different phases and events when it was given as `jd0` instead of `hjd0`. The cause was that the ephemeris was applied linearly in JD, which ignores the change of the light-travel time along the year (up to ±8.3 min). The reference epoch is now always converted to BJD<sub>TDB</sub> at that instant, and phases and events are computed in BJD<sub>TDB</sub>, the time stamp in which the period is constant. Therefore, the three time stamps of the same epoch give the same results. Results computed from `jd0` change by up to a few minutes, whereas those computed from `hjd0` change by the heliocentric–barycentric difference (a few seconds).
* New keys: `'bjd0'` in the three functions; `'events_bjd'` and `'events_jd'` in `periodic_event`; `'times_bjd'` in `obs_phase`; and `'times_bjd'`, `'times_hjd'` and `'times_jd'` (start and end of the observable window of each night) in `obs_phase_night`.
* `fits_catalog`: the observing night of HERMES now changes at 10 UTC (was 09 UTC).

Changes in the `obs` module (`night_info`, `visibility`, `binaralt`):
* The dip of the horizon is now computed with the exact coefficient 1.76′ √*h* = 0.02933° √*h* (was 0.0293° √*h*). Sunset and sunrise change by less than 0.5 s.

Changes in the `units` module (`logg_correction`, `eddington`, `vescape`):
* The electron-scattering opacity is now computed from the Thomson cross-section and the atomic mass unit of `astropy.constants`, κ<sub>e</sub> = σ<sub>T</sub> (1 + X) / (2 m<sub>u</sub>) ≈ 0.2003 (1 + X) cm<sup>2</sup> g<sup>−1</sup>, instead of the rounded value 0.20 (1 + X). Γ<sub>e</sub>, L<sub>edd</sub> and g<sub>rad</sub> change by 0.16 %.
* `vescape`: if v sin i ≥ v<sub>esc,rad</sub>, the function now issues a warning and returns `NaN` for `'v_esc_eff'`, as `eddington` does for `'logg_eff'` beyond the ΩΓ limit, instead of raising a `ValueError`. The error messages identify the argument `vsini`.

Other changes:
* The folder `Demos/` is renamed `Tutorials/`, with the input data in `Tutorials/data_and_results/<module>/data/`. The optional `demos` extra of `pyproject.toml` is renamed `tutorials` (`pip install -e ".[tutorials]"`).
* Module READMEs: new **Tutorial:** line in the *Function Reference* of every function, with the section of the tutorial that explains the function. Section *6. Demo* is replaced by *6. Tutorial*, and the references of the tutorials are added to the *References* section.
* Main README: new section *6. Tutorials* (contents of the tutorials and table of notebooks), and updated repository structure and installation of the `tutorials` extra.
* Contributing and code conventions ([`READMEs/conventions_README.md`](READMEs/conventions_README.md)): new section *2.15. Tutorials* (structure, blocks, level, examples, explanatory figures and references), **Tutorial:** label in the module READMEs (section 2.14) and checks of the tutorials (section 2.17).
* Sub- and superscripts of the READMEs and tutorials are now rendered on GitHub and Jupyter. The READMEs use HTML `<sub>`/`<sup>` tags (e.g. T<sub>eff</sub>, cm s<sup>−2</sup>), and the Markdown cells of the tutorials use inline LaTeX (sections 2.14 and 2.15 of the conventions).
* Minor revisions of some comments and functions.
* The writing of the READMEs, docstrings and tutorials was revised (short and clear sentences, connectors only where they clarify, present tense), without changes to the scientific content (new section *2.16. Writing Style* of the conventions).
* Input validation: every argument is now checked with the shared helpers of `support/` instead of inline checks, so that the same argument gives the same error message in the whole package (section 2.9 of the conventions). These helpers are `_check_real`, the new `_check_integer`, `_check_path`, `_check_string` and `_check_instance`, `_check_bool` (now in `support/units/units_support.py`), `_check_input_file`, `_check_output_file` (with optional argument name and label) and `_check_array`, which accepts arrays with any number of dimensions. `fits_catalog` validates its data directory with `_check_directory` of `prismas`.
* `tex`: `nobib`, `missingbib` and `dupbib` read the `.aux` and `.bib` files with the shared helpers `_read_cited_keys` and `_read_bib_entries`. The warnings of `tex` and of the continuum fit of `spec` point to the calling line (`stacklevel=2`).
* `units` tutorial: new example of `air2vac` (Sect. 1.3). `LICENSE`: the citation clause refers to Section 9 (*How to Cite*) of this README.
* `.gitignore`: the outputs of the tutorials (`Tutorials/data_and_results/*/results/`) are ignored.


### 7.1.7. v1.2.4 — Terminal Colors and Development Folder
*Released on 2026-12-05.*

This version introduces two features: PANORAMA colors its own output in terminals and in Jupyter, and a local development folder, `Dev/`, replaces the modules of the package while it is activated with `panorama.activate_dev()`.

**Terminal colors.** PANORAMA now colors its own terminal output in terminals and in Jupyter. The warnings and errors of other packages keep their format.
* Errors: the last line of the traceback (type and message) of an error raised inside PANORAMA is shown in red. The traceback, the error message and `str(e)` do not change. In Python sessions and scripts, the colors are added by `sys.excepthook`, and in IPython and Jupyter by the custom exception handler of IPython. If IPython already has a custom exception handler, it is kept and a warning is issued.
* Warnings: every warning of PANORAMA has one of two new categories, subclasses of `UserWarning` and `RuntimeWarning`, which are displayed as `PANORAMA_UserWarning` and `PANORAMA_RuntimeWarning` with the message in yellow. The filters on `UserWarning` / `RuntimeWarning` and `warnings.catch_warnings(record=True)` work as before.
* BREAKING: code that selects the warnings of PANORAMA by identity (e.g. `w.category is UserWarning`) no longer matches them. It must use `issubclass(w.category, UserWarning)` or the module of the category (`w.category.__module__`).
* Printed messages: the startup message, `panorama.functions()`, the keyboard help and the messages of `rmvspec` and `normspec`, the summaries of `find_models`, `needed_models` and `rename_tars`, and the messages of `binaralt` share a palette. Titles are cyan, completed actions green, warnings yellow, errors red, keys blue, and paths and separators dimmed. The numerical values of the tables are not colored.
* The messages of `normspec` now start with the prefix `[normspec]`, as those of `rmvspec`.
* Colors are written only to a terminal or to a Jupyter kernel, never to files or redirected output. The environment variables `NO_COLOR` (any non-empty value) or `PANORAMA_COLOR=0` disable them.

**Development folder.** New package-level functions `panorama.activate_dev(dev_dir=None)` and `panorama.deactivate_dev()`, alongside `panorama.functions()`:
* It activates the local folder `Dev/`, at the root of the repository, which has the same layout as `src/panorama/` and contains only the files under development. Until the function is called, PANORAMA ignores `Dev/`.
* After the call, each file of `Dev/` replaces the whole file of `src/panorama/` with the same relative path, and new modules (e.g. `Dev/sii.py` with `Dev/support/sii/`) are added to the package. Their public functions are exposed as `panorama.<function>` and listed by `panorama.functions()`, and a summary of the new and modified modules is printed.
* A top-level file of `Dev/` that cannot be imported is reported with a warning and skipped, so that a draft does not stop the activation of the other files. Files whose names start with an underscore (e.g. `Dev/_draft.py`) are never imported.
* A second call reloads the edited files without restarting the session.
* `panorama.deactivate_dev()` unloads the modules of `Dev/` and rebuilds the namespace, so that PANORAMA uses only `src/panorama/` again without restarting the session. Restarting the Python session also deactivates the folder.
* The files of `Dev/` use the same relative imports as those of `src/panorama/` and need no `__init__.py`. Therefore, they are copied to `src/panorama/` without modification once finished.
* `Dev/` is not tracked by git (`.gitignore`).

Changes in the `units` module (`logg_correction`):
* BREAKING: the default of `radiative` is now `False`. By default, only the centrifugal correction is applied, as required for gravities fitted with model atmospheres that include radiation pressure (e.g. FASTWIND, CMFGEN, TLUSTY or ATLAS). Calls that relied on the former default must pass `radiative=True`.

Changes in the `tex` module (`nobib`, `missingbib`, `dupbib`):
* The `.aux` and `.bib` files are read with `errors="replace"`, so that a file with invalid UTF-8 bytes no longer stops the function.
* BibTeX entries delimited by parentheses (`@article(key, ...)`) are recognized, as those delimited by braces.

Changes in the `obs` module (`estimate_exposure`, `estimate_SNR`, `obs_phase_night`):
* Fixed docstrings: in the read-out-noise dominated regime, the SNR grows faster than √t, not more slowly. The direction of the error of the √t scaling therefore depends on whether the reference exposure is shorter or longer than the new one, as the tutorial explains.
* `obs_phase_night`: the *Notes* state that a gap within the observable window of a night (e.g. a circumpolar target that sinks below `min_alt`) is counted as covered.

Other changes:
* Warnings issued by the internal helpers of `spec` (continuum fit) and `obs` (`fits_catalog`, reference epochs) now point to the line of the user's code, whatever the depth of the call chain (new helper `_caller_stacklevel` in `support/package/package_style.py`).
* Input validation: the remaining inline checks of `tex`, `spec`, `obs` and `support/package/` use the shared helpers `_check_real`, `_check_input_file` and `_check_instance`. The constraint errors of `_check_real` and `_check_integer` now include the unit of the argument, e.g. `Minimum altitude 'min_alt' must lie in [0, 90] (in deg). Got 95.0.`. `_check_real` raises a `ValueError` instead of an `OverflowError` for integers beyond the floating-point range.
* References: the PRISMAS paper is cited as published (Galán-Diéguez et al. 2026, *A&A*, 715, A80; formerly arXiv:2609.15331), and the `spec` README and tutorial cite the IACOB spectroscopic database (Simón-Díaz et al. 2011), the source of their example spectra.
* Module READMEs: warnings named with their PANORAMA categories, and corrected example messages.
* Tutorials: revised *Usage* and *Example* blocks of `units` and `tex`, and executed again.
* New internal module `support/package/package_style.py` (styles, warning categories and display hooks), and new helpers `_activate_dev_overlay`, `_deactivate_dev_overlay` and `_rebuild_namespace` in `support/package/package_support.py`. New helpers `_tool_message` and `_style_help` in `support/spec/spec_support.py`, and new optional argument `kind` of `_message_block` in `support/prismas/prismas_support.py`.
* Contributing and code conventions ([`READMEs/conventions_README.md`](READMEs/conventions_README.md)): new sections *1.1. Development Folder* and *2.18. Terminal Output*, and warning categories in section 2.9.
* Main README: description of the colors and of their environment variables in *3. Quick Start*, the folder `Dev/` in *5. Repository Structure* and the development folder in *8. Contributing and Code Conventions*. Module READMEs: updated *Internal Structure* tables.
* `obs` tutorial: the warnings of `fits_catalog` are selected by the module of their category. The tutorials are executed with `NO_COLOR=1`, so that the notebooks contain no escape sequences.
* Version 1.2.4 in pyproject.toml, CITATION.cff and README.

---
<br>

## 8. Contributing and Code Conventions

New modules and changes to existing code must follow the PANORAMA development conventions, described in detail in [`READMEs/conventions_README.md`](READMEs/conventions_README.md). This document covers how to add a module, the module and function layout, imports, code style, file handling, input validation, docstrings, returned results, figures, module READMEs, tutorials and checks.

In short:
* **Public vs. internal code:** only the functions of `src/panorama/<module>.py` without a leading underscore are public, and they are exposed as `panorama.<function>`. Everything else starts with an underscore, is internal and may change without notice. This includes the helpers and classes under `support/`, their methods, callbacks and nested functions.
* **Unique names:** function names must be unique across modules, because all of them share the `panorama` namespace.
* **Development folder:** new code and changes to existing code can be developed in the local folder `Dev/`, which has the same layout as `src/panorama/`. The command `panorama.activate_dev()` places its files in front of those of the package, and `panorama.deactivate_dev()` removes them (see [Section 1.1 of the conventions](READMEs/conventions_README.md#11-development-folder)).
* **Reference implementation:** the `tex` module (`tex.py`, `tex_README.md` and `tex_tutorial.ipynb`) is the model for new code and documentation. In addition, `units_tutorial.ipynb` is the model for the physical explanations of the tutorials.

---
<br>

## 9. How to Cite

If you use PANORAMA in your research, please cite the reference publications. The entry below is a placeholder, to be replaced by the ADS entry once the paper is published:

```bibtex
@ARTICLE{PANORAMA_Reference,
       author = {{Gal{\'a}n-Di{\'e}guez}, D. and others},
        title = "{PANORAMA: A Package for the Analysis of Rapidly Rotating Massive Stars}",
      journal = {xxx},
         year = {202X},
       volume = {xxx},
        pages = {xxx},
          doi = {xxx/xxx}
}
```

The same information is available in machine-readable form in [`CITATION.cff`](CITATION.cff) (GitHub shows it as *Cite this repository*).

Some modules implement methods published by other authors (e.g. IACOB-BROAD) or rely on external services and packages (e.g. VizieR, SIMBAD, Astropy). When you use them, please also cite the original works listed in the *References* section of the corresponding module README.

---
<br>

## 10. License

### 10.1. Summary
PANORAMA is distributed under the terms of the **MIT License with an additional citation requirement**. The full text is given in the [LICENSE](LICENSE) file, and its main terms are summarized below:

* **You may** use, copy, modify, merge, publish, distribute, sublicense and sell copies of the software, free of charge.
* **You must**:
  * keep the copyright notice and the license text in all copies or substantial portions of the software;
  * cite the reference publications given in [Section 9](#9-how-to-cite) in any academic, scientific or technical publication, presentation or public dissemination of results obtained in whole or in part with PANORAMA.
* **No warranty:** the software is provided "as is", without warranty of any kind, and the authors are not liable for any claim or damage arising from its use.

This summary is for convenience only, and the [LICENSE](LICENSE) file is the legally binding text. Because of the citation clause, the license is not the standard MIT License. It is therefore declared in `pyproject.toml` as `LicenseRef-MIT-Citation`.

<br>

### 10.2. Citation Requirement
The reference publications that the [LICENSE](LICENSE) file requires to be cited are given, with their BibTeX entries, in [Section 9](#9-how-to-cite). The methods implemented from the work of other authors should also be cited as indicated in the corresponding module README (see the [`READMEs/`](READMEs) folder).

---
<br>

## 11. AI Usage Disclaimer

Artificial intelligence (AI) tools have been used during the development of PANORAMA to search for bugs in the functions and to improve the code comments, docstrings and READMEs. All AI-generated suggestions have been carefully reviewed by the developers before being incorporated into the package.

---
<br>

## 12. Authors and Contact

* **D. Galán-Diéguez** – *Lead developer* – [dgalandieguez.astro@gmail.com](mailto:dgalandieguez.astro@gmail.com)
* **M. Arévalo-Morales** – *Co-developer of `BinarAlt`* – [marevalo@ull.edu.es](mailto:marevalo@ull.edu.es)

---
<br>

## 13. Project Links

* **Personal website:** [dgalandieguez.com](https://dgalandieguez.com)
* **PANORAMA website:** [dgalandieguez.com/PANORAMA](https://dgalandieguez.com/PANORAMA)
