# `panorama.tex` — Manuscript, Catalog and Figure Utilities

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT + citation](https://img.shields.io/badge/License-MIT%20%2B%20citation-yellow.svg)](../LICENSE)

> Bibliography checks for LaTeX manuscripts, VizieR and SIMBAD queries for lists of targets, and pickled figures that can be reopened and edited.

[← Back to the main README](../README.md)

---
<br>

## Table of Contents
1. [Overview](#1-overview)
2. [Function Summary](#2-function-summary)
3. [Function Reference](#3-function-reference)
4. [Dependencies](#4-dependencies)
5. [Internal Structure](#5-internal-structure)
6. [Tutorial](#6-tutorial)
7. [References](#7-references)

---
<br>

## 1. Overview

`tex` provides tools for the final stages of a spectroscopic project on (massive) stars:

* **Bibliography:** identification of the `.bib` entries that are never cited in the compiled manuscript, of the citations without a `.bib` entry and of duplicated entries. Duplicated entries share the same key or store the same paper under different keys.
* **Catalog queries:** retrieval of all the columns of a VizieR catalog for a list of targets, or of their coordinates, spectral types, B and V magnitudes and parallaxes from SIMBAD.
* **Figures:** saving of a figure together with a pickle copy. The copy can be reopened later to change labels, limits or annotations without rerunning the analysis.

<br>

**Conventions shared by the module:**
* Input and output file arguments accept a `str` or a `pathlib.Path`. Functions that return paths return `pathlib.Path` objects. Output directories are never created and must therefore exist.
* Bibliography checks read the `.aux` file of a full compilation (LaTeX + BibTeX/Biber + LaTeX). They support both the BibTeX format (`\citation`) and the biblatex format (`\abx@aux@cite`), with or without the refsection argument. The `@string`, `@comment` and `@preamble` blocks of the `.bib` file are not bibliography entries and are ignored.
* Object names are given either as a non-empty Python list or as a text file with the names in the first column. In the file, `#` comments, empty lines and any further columns are ignored. Names that contain spaces are written with underscores (e.g. `HD_91316`). Before the query, the names are normalized: underscores are replaced by spaces, and repeated spaces are collapsed (`HD_91316` → `HD 91316`, `BD+60_2522` → `BD+60 2522`).
* Catalog queries require internet access. Objects that are not found and objects whose query fails are kept with empty values (`nan` / `''`), so that the output preserves the input order. A failed query issues a warning, and so does an object that is not found in SIMBAD.
* Figures are saved following the PANORAMA A&A conventions (aligned labels, `bbox_inches='tight'`, `pad_inches=0.01` and 500 dpi by default), together with a pickle copy.
* All functions validate their inputs before any computation. They raise `TypeError` for wrong types, `FileNotFoundError` / `IsADirectoryError` / `NotADirectoryError` / `PermissionError` for invalid paths and `ValueError` for invalid values, including empty or non-finite ones. Error messages state the meaning of the argument, its name and, when relevant, its unit (e.g. `Column width 'col_width' must be positive (in characters). Got 0.`).

---
<br>

## 2. Function Summary

### Bibliography (`BIB`)

| Function | Description |
|---|---|
| [`nobib`](#nobib) | `.bib` entries never cited in the `.aux` file. |
| [`missingbib`](#missingbib) | Citations in the `.aux` file without a `.bib` entry. |
| [`dupbib`](#dupbib) | Duplicated `.bib` entries, by key and by DOI. |

<br>

### Catalog queries (`QUERY`)

| Function | Description |
|---|---|
| [`queryviz`](#queryviz) | Query a VizieR catalog for a list of objects and save a fixed-width table. |
| [`querysimbad`](#querysimbad) | Coordinates, spectral type, B, V, B−V and parallax from SIMBAD. |

<br>

### Figures (`MATPLOTLIB`)

| Function | Description |
|---|---|
| [`read_pkl`](#read_pkl) | Reopen a pickled figure to display or edit it. |
| [`savefig_pkl`](#savefig_pkl) | Save a figure in one or more formats plus a pickle copy. |

---
<br>

## 3. Function Reference

The arguments of each function are listed in an **Inputs** table and its outputs in a **Returns** table. Each entry ends with a link to the section of the module tutorial that explains the physical background, usage and results of the function. For functions that return a dictionary, the first row is the dictionary itself and the following rows are its keys. Nested keys are written as `[name]['key']` or `'outer'[name]['key']`.

### `nobib`
```python
nobib(
      aux_file : str | Path,
      bib_file : str | Path
    ) -> list[str]
```
Compares the citation keys of the compiled document (`.aux` file) with the keys defined in the `.bib` file and returns those that are never cited. Keys are compared case-sensitively, as LaTeX does. If the document uses `\nocite{*}`, a warning is issued and only explicit citations are compared. A typical application is the cleaning of a `.bib` file exported from the NASA Astrophysics Data System (ADS) before submission. The opposite check is performed by [`missingbib`](#missingbib), and duplicated entries are identified by [`dupbib`](#dupbib).

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `aux_file` | `str \| Path` | — | LaTeX `.aux` file produced during compilation. |
| `bib_file` | `str \| Path` | — | Bibliography `.bib` file. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `unused_keys` | `list[str]` | Alphabetically sorted keys present in the `.bib` file but never cited. |

**Raises:** `TypeError`, `FileNotFoundError`, `IsADirectoryError` or `PermissionError` for invalid paths.

**Tutorial:** [`tex_tutorial.ipynb`](../Tutorials/tex_tutorial.ipynb), Sect. 1.1 — entries never cited.

<br>

### `missingbib`
```python
missingbib(
           aux_file : str | Path,
           bib_file : str | Path
    ) -> list[str]
```
Performs the check opposite to that of `nobib`. The function returns the keys that are cited in the document but not defined in the `.bib` file. These keys produce "Citation undefined" warnings and `?` marks in the PDF. Keys are compared case-sensitively, as LaTeX does, so `sana2012` does not match `Sana2012`. The `\nocite{*}` wildcard is ignored without a warning.

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `aux_file` | `str \| Path` | — | LaTeX `.aux` file produced during compilation. |
| `bib_file` | `str \| Path` | — | Bibliography `.bib` file. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `missing_keys` | `list[str]` | Alphabetically sorted keys cited in the document but not defined in the `.bib` file. |

**Raises:** `TypeError`, `FileNotFoundError`, `IsADirectoryError` or `PermissionError` for invalid paths.

**Tutorial:** [`tex_tutorial.ipynb`](../Tutorials/tex_tutorial.ipynb), Sect. 1.2 — citations without an entry.

<br>

### `dupbib`
```python
dupbib(
       bib_file : str | Path
    ) -> dict[str, dict]
```
Finds the keys defined more than once and the DOIs shared by several keys, a situation that is common when `.bib` files from different projects are merged. Keys are compared case-insensitively, because BibTeX treats them in this way. Duplicated keys make BibTeX stop with a "Repeated entry" error, whereas biblatex silently keeps the first entry. DOIs can be given in braces or in quotes. They are compared case-insensitively after the removal of any `http://` or `https://` prefix to `doi.org/` or `dx.doi.org/`. In contrast to `nobib` and `missingbib`, which compare keys case-sensitively, `dupbib` reports keys such as `Sana2012` and `sana2012` as duplicates.

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `bib_file` | `str \| Path` | — | Bibliography `.bib` file. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `results_dict` | `dict[str, dict]` | Dictionary with the keys below. |
| `'keys'` | `dict[str, int]` | `{key: number of occurrences}` for keys defined more than once (case-insensitive comparison; first spelling found). Empty dictionary if there are no duplicated keys. |
| `'dois'` | `dict[str, list[str]]` | `{normalized DOI: [keys]}` for DOIs shared by more than one entry. Empty dictionary if there are no duplicated DOIs. |

**Raises:** `TypeError`, `FileNotFoundError`, `IsADirectoryError` or `PermissionError` for invalid paths.

**Tutorial:** [`tex_tutorial.ipynb`](../Tutorials/tex_tutorial.ipynb), Sect. 1.3 — duplicated entries.

<br>

### `queryviz`
```python
queryviz(
         input_file  : str | Path | list[str],
         catalog     : str,
         output_file : str | Path = "vizier_output.txt",
         col_width   : int = 15
    ) -> None
```
Queries a VizieR catalog for each object and requests all its columns. The function keeps the first row returned, i.e. the first match within the default search radius of `astroquery.vizier`, and it does not set this radius. In crowded fields, this match must be checked. VizieR resolves the object names with Sesame, the name resolver of the Centre de Données astronomiques de Strasbourg (CDS). Sesame queries SIMBAD, NED and VizieR. The output table contains the column `Object`, followed by every catalog column with the names taken from the first successful query. The columns are left-aligned and padded to `col_width` characters, and the rows follow the order of the input. Values longer than `col_width` are not truncated and merge with the next column. Therefore, catalogs with long fields require wider columns. Objects without data get `nan` in every column, and queries that raise an error also issue a warning.

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `input_file` | `str \| Path \| list[str]` | — | Non-empty list of object names, or text file with the names in the first column. |
| `catalog` | `str` | — | VizieR catalog identifier (e.g. `I/239/hip_main`, `I/355/gaiadr3`, `B/mk/mktypes`). |
| `output_file` | `str \| Path` | `"vizier_output.txt"` | Output file (its directory must exist). |
| `col_width` | `int` | `15` | Fixed column width [characters]; positive. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `None` | `None` | The results are written to `output_file`. |

**Raises:** `TypeError` for wrong types; `FileNotFoundError`, `IsADirectoryError`, `NotADirectoryError` or `PermissionError` for invalid paths; `ValueError` if the list is empty or contains empty names, the file contains no names, `catalog` is empty or `col_width` is not positive; `RuntimeError` if every query fails or returns no data.

**Tutorial:** [`tex_tutorial.ipynb`](../Tutorials/tex_tutorial.ipynb), Sect. 2.1 — VizieR catalogs.

<br>

### `querysimbad`
```python
querysimbad(
            input_file  : str | Path | list[str],
            output_file : str | Path | None = None
    ) -> dict[str, dict]
```
Retrieves from SIMBAD the main identifier, ICRS coordinates (epoch J2000), spectral type, Johnson B and V magnitudes, observed B − V color and parallax of each object. The coordinates are given both in degrees and in sexagesimal format. The function works with both the TAP-based astroquery API (≥ 0.4.8) and the legacy API. An object that is not found, or whose query fails, issues a warning and keeps empty values. Because (B − V)<sub>0</sub> ≈ −0.26 to −0.32 mag for O and early-B stars, `B-V` provides a first estimate of the color excess E(B − V) and of the extinction A<sub>V</sub> ≈ 3.1 E(B − V). SIMBAD spectral types are compiled from sources of heterogeneous quality. For OB stars, homogeneous classifications (e.g. GOSSS, IACOB) are preferable when they are available.

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `input_file` | `str \| Path \| list[str]` | — | Non-empty list of object names, or text file with the names in the first column. |
| `output_file` | `str \| Path \| None` | `None` | Tab-separated output file (`Object` followed by the keys below); if `None`, the results are returned but not written. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `results_dict` | `dict[str, dict]` | Dictionary keyed by the input object names (`name`); each value is a dictionary with the keys below. |
| `[name]['main_id']` | `str` | SIMBAD main identifier (`''` if not found). |
| `[name]['ra']` | `float` | Right ascension (ICRS, epoch J2000) [deg] (`NaN` if not available). |
| `[name]['dec']` | `float` | Declination (ICRS, epoch J2000) [deg] (`NaN` if not available). |
| `[name]['ra_hms']` | `str` | Right ascension as `hh:mm:ss.ss` (`''` if not available). |
| `[name]['dec_dms']` | `str` | Declination as `±dd:mm:ss.s` (`''` if not available). |
| `[name]['sp_type']` | `str` | Spectral type (`''` if not available). |
| `[name]['B']` | `float` | Johnson B magnitude [mag] (`NaN` if not available). |
| `[name]['V']` | `float` | Johnson V magnitude [mag] (`NaN` if not available). |
| `[name]['B-V']` | `float` | Observed B − V color [mag] (`NaN` if any magnitude is not available). |
| `[name]['plx']` | `float` | Parallax [mas] (`NaN` if not available). |

**Raises:** `TypeError` for wrong types; `FileNotFoundError`, `IsADirectoryError`, `NotADirectoryError` or `PermissionError` for invalid paths; `ValueError` if the list is empty or contains empty names, or the file contains no names; `RuntimeError` if SIMBAD cannot be configured (e.g. no internet access).

**Tutorial:** [`tex_tutorial.ipynb`](../Tutorials/tex_tutorial.ipynb), Sect. 2.2 — SIMBAD: spectral types, photometry and color excess.

<br>

### `read_pkl`
```python
read_pkl(
         filename : str | Path,
         show     : bool = True
    ) -> Figure
```
Loads a pickled `matplotlib` figure, which is registered again with `pyplot`. The function optionally displays the figure and returns it, so that it can be edited and saved again (e.g. with `savefig_pkl`). Only pickle files from trusted sources should be opened, because unpickling can execute arbitrary code. Pickled figures are tied to the `matplotlib` version that created them. In addition, figures made with LaTeX text need LaTeX and the same preamble packages to be drawn again. With a non-interactive backend (e.g. `Agg`), `show=True` opens no window, whereas with the inline backend of Jupyter the figure is shown in the notebook.

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `filename` | `str \| Path` | — | Pickle file containing the figure. |
| `show` | `bool` | `True` | Display the figure with `plt.show()`. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `fig` | `Figure` | The loaded `matplotlib.figure.Figure`, which can be modified (e.g. labels, limits, annotations) and saved again. |

**Raises:** `TypeError` for wrong types; `FileNotFoundError`, `IsADirectoryError` or `PermissionError` for invalid paths; `RuntimeError` if the file cannot be unpickled or does not contain a figure.

**Tutorial:** [`tex_tutorial.ipynb`](../Tutorials/tex_tutorial.ipynb), Sect. 3.2 — reopening and editing figures.

<br>

### `savefig_pkl`
```python
savefig_pkl(
            fig      : Figure,
            filename : str | Path,
            formats  : list[str] | tuple[str, ...] = ("pdf",),
            dpi      : int | float = 500,
            close    : bool = True
    ) -> list[Path]
```
Aligns the axis labels, saves the figure in each requested format with the PANORAMA conventions (`bbox_inches='tight'`, `pad_inches=0.01`) and writes a pickle copy before the figure is closed. A known extension in `filename`, i.e. `.pkl` or one of the requested formats, is removed. Therefore, `"figs/HD91316_SiIII.pdf"` and `"figs/HD91316_SiIII"` are equivalent. In contrast, any other suffix is kept as part of the base name (e.g. `"figs/SiIII_4552.62"` → `SiIII_4552.62.pdf`). A single format can be given as a string (e.g. `formats="png"`), and formats are case-insensitive (`".PDF"` → `pdf`).

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `fig` | `Figure` | — | `matplotlib.figure.Figure` to save. |
| `filename` | `str \| Path` | — | Path and base filename (extension optional; its directory must exist). |
| `formats` | `list[str] \| tuple[str, ...]` | `("pdf",)` | Image formats (`pdf`, `png`, `eps`, `svg`...); `pkl` is always written and is not allowed in the list. |
| `dpi` | `int \| float` | `500` | Resolution [dots per inch]; finite and positive. |
| `close` | `bool` | `True` | Close the figure after saving to free memory. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `written_files` | `list[Path]` | Paths of the files written (image formats first, pickle last). |

**Raises:** `TypeError` for wrong types; `FileNotFoundError`, `IsADirectoryError` or `NotADirectoryError` for invalid paths; `ValueError` if `formats` is empty, contains an empty format or `pkl`, or `dpi` is not finite or not positive.

**Tutorial:** [`tex_tutorial.ipynb`](../Tutorials/tex_tutorial.ipynb), Sect. 3.1 — saving figures with a pickle copy.

---
<br>

## 4. Dependencies

| Package | Used for |
|---|---|
| `astropy` | Coordinate conversions (`querysimbad`). |
| `astroquery` | VizieR and SIMBAD queries (`queryviz`, `querysimbad`; require internet access). |
| `matplotlib` | Saving and reopening figures (`savefig_pkl`, `read_pkl`). |
| `numpy` | Numerical checks and missing values. |
| `tqdm` | Progress bars of the catalog queries. |

---
<br>

## 5. Internal Structure

| Path | Content |
|---|---|
| `src/panorama/tex.py` | Public functions, grouped in three sections: `BIB`, `QUERY`, `MATPLOTLIB`. |
| `src/panorama/support/tex/tex_support.py` | Shared helpers, in four groups. `FILES`: validation of path arguments, input files and output files, so that file arguments give the same error messages in the whole package. `_check_path` checks that a path is a str or `os.PathLike` and converts it to `Path`. It is reused by every module. `_check_input_file` is used by `nobib`, `missingbib`, `dupbib` and `read_pkl`. It is also reused by `panorama.spec.readspec`, by `panorama.prismas.needed_models` and by the catalog reader and SPAMMS runner of `prismas`, `_read_catalog` and `_run_spamms`. `_check_output_file` is used by `queryviz`, `querysimbad` and `savefig_pkl` (with the argument name `filename`). It is also reused by `writespec`, `rmvspec` and `normspec` of `spec`, by `fits_catalog` of `obs` and by `find_models` and `needed_models` of `prismas`. `BIB`: reading of the citation keys of a LaTeX `.aux` file (`_read_cited_keys`, shared by `nobib` and `missingbib`) and of the entries and keys of a `.bib` file (`_read_bib_entries`, shared by `nobib`, `missingbib` and `dupbib`). `OBJECTS`: reading and validation of the lists or files of object names (`_read_object_names`) and normalization of the names before the SIMBAD and VizieR queries (`_normalize_name`), both shared by `queryviz` and `querysimbad`. `QUERY`: reading of a field of a SIMBAD result row with the column names of both the TAP-based API (astroquery >= 0.4.8) and the legacy API (`_get_simbad_field`), and tolerant conversion of catalog values to float, with NaN for missing data (`_to_float`). Both helpers are used by `querysimbad`. |
| `src/panorama/support/units/units_support.py` | Validation of real numbers (`_check_real`, for `dpi`), integers (`_check_integer`, for `col_width`), boolean flags (`_check_bool`, for `show` and `close`), strings (`_check_string`, for `catalog`, the image formats and the object names) and figures (`_check_instance`, for `fig`). |
| `src/panorama/support/package/package_style.py` | Terminal style shared by the whole package (see [Section 2.18 of the conventions](conventions_README.md#218-terminal-output)): category of the warnings of PANORAMA (`_PanoramaUserWarning`), displayed as `PANORAMA_UserWarning` and in color by the hooks that the package `__init__.py` installs. |

---
<br>

## 6. Tutorial

The Jupyter notebook [`Tutorials/tex_tutorial.ipynb`](../Tutorials/tex_tutorial.ipynb) explains every function of the module, with one section per group and one subsection per function. Each subsection gives the **background**, the **usage** of the function, a worked **example** and the **interpretation** of the results. The background describes how LaTeX and BibTeX resolve citations, ADS bibcodes and DOIs, the VizieR and SIMBAD databases, parallaxes, color excess and extinction, and figure formats. The three sections cover:

* **Bibliography:** uncited entries, citations without an entry, and duplicated keys and DOIs of a *mock* manuscript.
* **Catalog queries:** Hipparcos and Gaia DR3 data of three OB stars, whose names are read from a list and from a text file, and their SIMBAD spectral types and photometry. The color excess, extinction and absolute magnitude of the stars are derived from these data.
* **Figures:** a figure in the A&A single-column format, which is saved with its pickle copy, reopened and edited.

Input files are written to `Tutorials/data_and_results/tex/data/` and outputs to `Tutorials/data_and_results/tex/results/`. The catalog queries require internet access and `astroquery`. Without them, the queries print `Skipped: ...`, and the rest of the notebook still runs.

```bash
pip install -e ".[tutorials]"         # PANORAMA + JupyterLab and PyQt6 (tutorial extras)
cd Tutorials
jupyter lab tex_tutorial.ipynb        # Or: jupyter notebook tex_tutorial.ipynb
```

---
<br>

## 7. References

* Astropy Collaboration, Price-Whelan, A. M., Lim, P. L. et al. 2022, *ApJ*, 935, 167 — `astropy` (coordinate conversions).
* Cardelli, J. A., Clayton, G. C. & Mathis, J. S. 1989, *ApJ*, 345, 245 — interstellar extinction law and R<sub>V</sub> (tutorial, Sect. 2.2).
* ESA 1997, *The Hipparcos and Tycho Catalogues*, ESA SP-1200 — the Hipparcos catalog (tutorial, Sect. 2.1).
* Gaia Collaboration, Vallenari, A., Brown, A. G. A. et al. 2023, *A&A*, 674, A1 — Gaia Data Release 3 (tutorial, Sect. 2.1).
* Ginsburg, A., Sipőcz, B. M., Brasseur, C. E. et al. 2019, *AJ*, 157, 98 — `astroquery`.
* Hunter, J. D. 2007, *CSE*, 9, 90 — `matplotlib`.
* Ochsenbein, F., Bauer, P. & Marcout, J. 2000, *A&AS*, 143, 23 — the VizieR database.
* Wenger, M., Ochsenbein, F., Egret, D. et al. 2000, *A&AS*, 143, 9 — the SIMBAD database.
