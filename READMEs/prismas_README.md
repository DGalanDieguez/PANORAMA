# `panorama.prismas` — Model Atmospheres, SPAMMS Grid Checks and PRISMAS Archives

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT + citation](https://img.shields.io/badge/License-MIT%20%2B%20citation-yellow.svg)](../LICENSE)

> Selection of the Kurucz and TLUSTY model atmospheres of a PRISMAS run, SPAMMS grid check (needed grid entries and their model atmospheres), and renaming of the archives produced by PRISMAS in HPC mode.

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

PRISMAS (`prismas.py`; [GitHub link](https://github.com/DGalanDieguez/PRISMAS)), the code that computes intensity grids of synthetic spectra from model atmospheres, is used for the modeling of (massive) stars with SPAMMS. The `prismas` module prepares and post-processes the runs of PRISMAS and covers three tasks:

* **Model atmospheres:** the models of a grid are selected by effective temperature, surface gravity and composition from the model catalogs distributed with PANORAMA. The list of model names can be written to a file (e.g. for an HTCondor submission). In addition, the model files can be located in a local copy of the grid and copied from it.
* **SPAMMS:** the SPAMMS grid check is run for one or several input files. It provides the grid entries needed by these files, the model atmospheres that can be computed with PRISMAS, the entries outside the grid, and a figure of the needed entries on the grid.
* **Archives:** in HPC (high-performance computing) mode (`--opt 2`), PRISMAS names the `.tar.gz` archives after their input model. The module renames these archives to the names of modes 0 / 1, which are built from the stellar parameters.

<br>

**Conventions shared by the module:**
* **Model grids** are identified by the case-insensitive codes of `--mode` in `prismas.py`: `'KC'` (Kurucz-Castelli ATLAS9 ODFNEW), `'KM'` (Kurucz-Mészáros ATLAS9 APOGEE) and `'T'` (TLUSTY OSTAR2002 / BSTAR2006). Models are identified by their names without file extension, as listed in the catalogs of `src/panorama/support/prismas/models_grids/`:
  * `'KC'`: `m0.50t03500g0.0am05ak2odfnew` (file `.dat`). An `a` before `k2` marks the alpha-enhanced models ([α/M] = +0.4).
  * `'KM'`: `amm03cm03om03t10000g20v20` (file `.mod`). Abundance codes ending in 3 or 8 denote quarter steps (`m03` = −0.25 dex).
  * `'T'`: `G30000g400v10` (OSTAR2002) and `BG20000g300v2` (BSTAR2006) (files `.7`, `.5` and `.nst`). The composition letter gives Z / Z<sub>☉</sub> with the values adopted in `prismas.py` (`C` = 2, `G` = 1, `L` = 1/2, `S` = 1/5, `T` = 1/10, `V` = 0.032, `W` = 1/50, `X` = 1/100, `Y` = 1/1000, `Z` = 0).
* **Stellar parameters** use the PANORAMA units: `teff` [K], `logg` = log<sub>10</sub>(g / [cm s<sup>−2</sup>]), `met` = [M/H] [dex] for Kurucz or Z / Z<sub>☉</sub> for TLUSTY, `alpha` = [α/M] [dex] and `carbon` = [C/M] [dex]. Parameters not defined for a grid are `NaN` (`alpha` and `carbon` for `'T'`, `carbon` for `'KC'`). Microturbulences are given in km/s.
* **SPAMMS grid entries** and the **archives of modes 0 / 1** follow the same naming, with signed values written as `m` (−) / `p` (+): `T{teff}_G{logg}_Z{Z/Zsun}_V{vmic}` for `'T'`, `T{teff}_G{logg}_M{±[M/H]}_a{±alpha}_V{vmic}` for `'KC'` (or the SPAMMS naming `T{teff}_G{logg}_M[a]{±[M/H]}_V{vmic}`) and `T{teff}_G{logg}_M{±[M/H]}_a{±alpha}_c{±carbon}_V{vmic}` for `'KM'` (e.g. `T30000_G4.00_Z1.000_V10`, `T49000_G4.50_Mm0.500_ap0.400_V2`).
* The **TLUSTY catalog** used for the selection (`T_OSTAR02+BSTAR06models.dat`) merges both subgrids: BSTAR2006 from 15000 to 28000 K and OSTAR2002 from 27500 to 55000 K (see [TLUSTY subgrids and their overlap](#tlusty-subgrids-and-their-overlap)). The full listings of both subgrids are used only for the figure of `needed_models`.
* Each catalog is read once per Python session and kept in memory. The first `'KM'` request, which involves about 850000 models, takes a few seconds.
* Directory and file arguments accept a `str` or a `pathlib.Path`; returned paths are `pathlib.Path` objects. Output directories are never created and must therefore exist.
* All functions validate their inputs before computing (`TypeError` for wrong types, `FileNotFoundError` / `IsADirectoryError` / `NotADirectoryError` / `PermissionError` for paths, `ValueError` for invalid values, including empty or non-finite ones). Error messages name the meaning of the argument, the argument and, when relevant, its unit (e.g. `Effective temperature range 'teff' must satisfy min <= max. Got (35000.0, 25000.0).`).


<br>

### TLUSTY subgrids and their overlap

The TLUSTY grid (`'T'`) combines two subgrids that overlap in effective temperature:

| Subgrid | T<sub>eff</sub> range [K] | T<sub>eff</sub> step [K] | Model names |
|---|---|---|---|
| OSTAR2002 (Lanz & Hubeny 2003) | 27500-55000 | 2500 | `G30000g400v10` |
| BSTAR2006 (Lanz & Hubeny 2007) | 15000-30000 | 1000 | `BG20000g300v2` |

* **Overlap (27500-30000 K):** the OSTAR2002 models are recommended. Therefore, they are used from 27500 K onward whenever a model exists in that subgrid.
* **Interpolation:** when a T<sub>eff</sub> required by SPAMMS does not fall exactly on a model, the spectra are weighted between the two closest models, the lower node T<sub>i</sub> and the upper node T<sub>s</sub>. Both nodes must belong to the same subgrid, so that models of different subgrids are never mixed in the weighting.
* **Exception at 28000 K:** only for 27000 K < T<sub>eff</sub> < 27500 K (e.g. 27400 K), the nodes are the BSTAR2006 models at T<sub>i</sub> = 27000 K and T<sub>s</sub> = 28000 K. This is the only case in which a BSTAR2006 model is used inside the overlap. From 27500 K onward, the OSTAR2002 nodes are used (e.g. 27700 K or 28500 K are interpolated between the OSTAR2002 models at 27500 and 30000 K).
* **Selection catalog:** for this reason, `T_OSTAR02+BSTAR06models.dat` lists BSTAR2006 from 15000 to 28000 K (including all the BSTAR2006 models at 28000 K) and OSTAR2002 from 27500 to 55000 K. The other BSTAR2006 models of the overlap (29000 and 30000 K) are never needed and are left out, because the OSTAR2002 nodes are used from 27500 K onward and SPAMMS therefore never requests 29000 K.
* **Subgrid of each SPAMMS entry** (`needed_models`): OSTAR2002 for T<sub>eff</sub> ≥ 27500 K except 28000 K, and BSTAR2006 otherwise (also at 28000 K). If the model only exists in the other subgrid, that subgrid is used instead.

| T<sub>eff</sub> [K] | Subgrid used |
|---|---|
| 15000-27000 | BSTAR2006 |
| 27500 | OSTAR2002 |
| 28000 | BSTAR2006 (upper node only for 27000 K < T<sub>eff</sub> < 27500 K) |
| 29000 | — (never requested by SPAMMS; not in the selection catalog) |
| 30000-55000 | OSTAR2002 |

---
<br>

## 2. Function Summary

### Model atmospheres (`MODELS`)

| Function | Description |
|---|---|
| [`find_models`](#find_models) | Models of a grid within the requested ranges of the stellar parameters, optionally copied from a local copy of the grid. |

<br>

### SPAMMS (`SPAMMS`)

| Function | Description |
|---|---|
| [`needed_models`](#needed_models) | Grid entries needed by SPAMMS, their model atmospheres and a figure of the entries on the grid. |

<br>

### Archives (`ARCHIVES`)

| Function | Description |
|---|---|
| [`rename_tars`](#rename_tars) | Renaming of the archives of PRISMAS HPC mode to the names of modes 0 / 1. |

---
<br>

## 3. Function Reference

The arguments of each function are listed in an **Inputs** table and its outputs in a **Returns** table. Each function entry ends with a link to the section of the module tutorial that explains its physical background, usage and results. For functions that return a dictionary (or a list of dictionaries), the first row describes the container itself and the following rows describe its keys. The keys of a nested container are written as `'outer'[i]['key']`.

### `find_models`
```python
find_models(
            grid        : str,
            teff        : int | float | list[float] | tuple[float | None, float | None] | None = None,
            logg        : int | float | list[float] | tuple[float | None, float | None] | None = None,
            met         : int | float | list[float] | tuple[float | None, float | None] | None = None,
            alpha       : int | float | list[float] | tuple[float | None, float | None] | None = None,
            carbon      : int | float | list[float] | tuple[float | None, float | None] | None = None,
            modeldir    : str | Path | None = None,
            recursive   : bool = False,
            output_dir  : str | Path | None = None,
            output_file : str | Path | None = None,
            verbose     : bool = True
    ) -> list[dict]
```
Searches the model catalog of a grid for the models that fulfill every criterion and returns them sorted by (`teff`, `logg`, `met`, `alpha`, `carbon`). Each criterion accepts `None` (no filter), a single value (`25000`), a list of discrete values (`[25000, 27500]`), a closed range (`(25000, 35000)`) or an open range with any limit set to `None` (`(None, 3.5)`). Comparisons use an absolute tolerance of 10<sup>−6</sup>, so that the fractional TLUSTY metallicities can also be selected with a range (e.g. `met=(0.03, 0.04)` for Z / Z<sub>☉</sub> = 0.032). A criterion not defined for the grid (e.g. `alpha` for `'T'`) must be `None`.

With `modeldir`, the files of each model are searched for in that directory and, with `recursive`, also in its subdirectories, which are visited in alphabetical order. The file names of a model consist of its name followed by each extension of the grid: `.dat` for `'KC'`, `.mod` for `'KM'`, and `.7`, `.5` and `.nst` for `'T'`. Because `prismas.py` needs all of them, only the complete models, for which every file of the grid is found, are copied to `output_dir`. Each of the following cases is reported in a single warning: models without files; TLUSTY models with only some of their files, which are not copied; and file names repeated in several subdirectories, of which the first one is used. A typical use writes the list of models of a PRISMAS run for an HTCondor submission (`output_file`) or copies the models from the full grid to a working directory (`modeldir` + `output_dir`).

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `grid` | `str` | — | Model grid: `'KC'`, `'KM'` or `'T'` (case-insensitive). |
| `teff` | `int \| float \| list[float] \| tuple[float \| None, float \| None] \| None` | `None` | Effective temperature selection [K]; positive values. |
| `logg` | `int \| float \| list[float] \| tuple[float \| None, float \| None] \| None` | `None` | Surface gravity selection [log<sub>10</sub>(g / [cm s<sup>−2</sup>])]. |
| `met` | `int \| float \| list[float] \| tuple[float \| None, float \| None] \| None` | `None` | Metallicity selection: [M/H] [dex] for `'KC'` / `'KM'`, Z / Z<sub>☉</sub> (non-negative) for `'T'`. |
| `alpha` | `int \| float \| list[float] \| tuple[float \| None, float \| None] \| None` | `None` | Alpha enhancement [α/M] selection [dex]; only for `'KC'` and `'KM'`. |
| `carbon` | `int \| float \| list[float] \| tuple[float \| None, float \| None] \| None` | `None` | Carbon abundance [C/M] selection [dex]; only for `'KM'`. |
| `modeldir` | `str \| Path \| None` | `None` | Existing directory with the model files (`--modeldir` of `prismas.py`); `None` = only the catalog is searched. |
| `recursive` | `bool` | `False` | Also search the subdirectories of `modeldir`. |
| `output_dir` | `str \| Path \| None` | `None` | Existing, writable directory, different from `modeldir` (and not inside it with `recursive`), to which the files of the complete models are copied (existing files are overwritten); requires `modeldir`. |
| `output_file` | `str \| Path \| None` | `None` | Text file where the names of the selected models are written, one per line (its directory must exist). |
| `verbose` | `bool` | `True` | Print a summary table (first 50 models), with the files found in `modeldir`. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `models` | `list[dict]` | Selected models, sorted by (`teff`, `logg`, `met`, `alpha`, `carbon`); each element is a dictionary with the keys below. |
| `[i]['model']` | `str` | Model name, without file extension. |
| `[i]['grid']` | `str` | Model grid code (`'KC'`, `'KM'` or `'T'`). |
| `[i]['subgrid']` | `str` | `'OSTAR2002'` or `'BSTAR2006'` for `'T'`; `''` for Kurucz. |
| `[i]['teff']` | `float` | Effective temperature [K]. |
| `[i]['logg']` | `float` | Surface gravity [log<sub>10</sub>(g / [cm s<sup>−2</sup>])]. |
| `[i]['met']` | `float` | [M/H] [dex] for `'KC'` / `'KM'`; Z / Z<sub>☉</sub> for `'T'`. |
| `[i]['alpha']` | `float` | Alpha enhancement [α/M] [dex] (`NaN` for `'T'`). |
| `[i]['carbon']` | `float` | Carbon abundance [C/M] [dex] (`NaN` except for `'KM'`). |
| `[i]['files']` | `list[Path]` | Files of the model found in `modeldir`, in the order of the extensions of the grid (copied to `output_dir` only if every file of the model is found); `[]` if `modeldir` is `None` or no file is found. |

**Raises:** `TypeError` for wrong types; `ValueError` for an unsupported grid, invalid criteria (non-finite values, empty lists, ranges without limits or with min > max, criteria not defined for the grid), or `output_dir` given without `modeldir`, equal to it or inside it with `recursive`; `FileNotFoundError`, `NotADirectoryError`, `IsADirectoryError` or `PermissionError` for invalid paths or a catalog not installed; `RuntimeError` if the catalog contains no valid model name.

**Tutorial:** [`prismas_tutorial.ipynb`](../Tutorials/prismas_tutorial.ipynb), Sect. 1.1 — selecting the models of a grid.

<br>

### `needed_models`
```python
needed_models(
              spamms_inputs : str | Path | list[str | Path],
              spamms_dir    : str | Path,
              grid          : str,
              output_name   : str | Path = "spamms",
              show          : bool = False,
              verbose       : bool = True
    ) -> dict[str, list | dict | Path | Figure | None]
```
Runs the SPAMMS grid check for each input file, collects the grid entries that SPAMMS reports as missing, and matches them with the model atmospheres of the grid. The matching uses the same catalogs and decoding as [`find_models`](#find_models).

SPAMMS is run from `spamms_dir` with the Python interpreter of the current session as `python <script> -i <input file> -c -n <n_cores>`, using every core allocated to the process. The SPAMMS script is chosen from the case-insensitive name of each input file without extension: `spamms_disk.py` if it ends in `_disk`, `spamms_noreflec.py` if it ends in `_noreflec`, and `spamms.py` otherwise. Only the scripts needed by the input files must exist in `spamms_dir`. Input files outside `spamms_dir` are copied there for the run and always removed afterwards, even if SPAMMS fails, the copy is partial or the run is interrupted. An input file already there with the same content is used and kept. In contrast, a different file with the same name is never overwritten, and that run fails.

The progress is printed as one line per input file. A failed run reports its exit status and the last error line of SPAMMS, and its input file is skipped. With `verbose`, the warnings printed by SPAMMS and the reason for each failed run are printed as aligned blocks after all the runs. Otherwise, they are issued as one Python warning per input file. If SPAMMS fails for every input file, the `RuntimeError` lists the reason for each failure.

Entries with T<sub>eff</sub> = 0 or 1000 K are dummy entries (disk patches of SPAMMS). They are neither matched nor plotted, but they are listed in the `_missing.dat` file with model `dummy`. For TLUSTY, OSTAR2002 is used for T<sub>eff</sub> ≥ 27500 K and BSTAR2006 otherwise, with a fallback to the other subgrid. The exception is 28000 K, which is taken from BSTAR2006 as the upper node of the interpolation for 27000 K < T<sub>eff</sub> < 27500 K (see [TLUSTY subgrids and their overlap](#tlusty-subgrids-and-their-overlap)).

The figure shows the grid nodes (for `'T'`, the full OSTAR2002 and BSTAR2006 listings) and, on top of them, the needed entries with larger markers. The needed entries are drawn as black crosses inside the grid and as red crosses surrounded by a red circle outside it. The axes are reversed (hot / low gravity to the left / top), and the legend is placed above the axes. The figure is returned open, so that it can be saved, e.g. with [`savefig_pkl`](tex_README.md#savefig_pkl).

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `spamms_inputs` | `str \| Path \| list[str \| Path]` | — | SPAMMS input files: a directory (every `*.txt` file in it, in alphabetical order), a single file, or a list (or tuple) of files with unique names. |
| `spamms_dir` | `str \| Path` | — | Directory where SPAMMS is installed (`spamms.py`, `spamms_disk.py`, `spamms_noreflec.py`); SPAMMS is run from it. |
| `grid` | `str` | — | Model grid of the input files: `'KC'`, `'KM'` or `'T'` (case-insensitive). |
| `output_name` | `str \| Path` | `"spamms"` | Path and base name of the two output files, `<output_name>_<grid>_tocompute.dat` and `<output_name>_<grid>_missing.dat` (a file extension is removed; their directory must exist and existing files are overwritten). |
| `show` | `bool` | `False` | Display the figure with `plt.show()` (the figure is returned in any case). |
| `verbose` | `bool` | `True` | Print the progress of the SPAMMS runs, the SPAMMS warnings and failures, and a summary (if `False`, the warnings and failures are issued as Python warnings). |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `results_dict` | `dict[str, list \| dict \| Path \| Figure \| None]` | Dictionary with the keys below. |
| `'needed'` | `list[str]` | Alphabetically sorted grid entries needed by all the input files, without duplicates (e.g. `T30000_G4.00_Z1.000_V10`). |
| `'per_file'` | `dict[str, list[str]]` | `{input file name: [grid entries]}` (`[]` if none is missing); files whose run failed are not included. |
| `'models'` | `list[dict]` | Needed entries whose model is in the grid and can therefore be computed with PRISMAS; each element is a dictionary with the keys below. |
| `'models'[i]['name']` | `str` | SPAMMS grid entry. |
| `'models'[i]['model']` | `str` | Model atmosphere without file extension (e.g. `G30000g400v10`). |
| `'models'[i]['subgrid']` | `str` | `'OSTAR2002'` or `'BSTAR2006'` for `'T'`; `''` for Kurucz. |
| `'models'[i]['teff']` | `float` | Effective temperature [K]. |
| `'models'[i]['logg']` | `float` | Surface gravity [log<sub>10</sub>(g / [cm s<sup>−2</sup>])]. |
| `'models'[i]['met']` | `float` | [M/H] [dex] for `'KC'` / `'KM'`; Z / Z<sub>☉</sub> for `'T'`. |
| `'models'[i]['alpha']` | `float` | Alpha enhancement [α/M] [dex] (`NaN` for `'T'`). |
| `'models'[i]['carbon']` | `float` | Carbon abundance [C/M] [dex] (`NaN` except for `'KM'`). |
| `'models'[i]['vmic']` | `float` | Microturbulence of the synthesis [km/s]. |
| `'not_in_grid'` | `list[str]` | Entries without a model atmosphere in the catalog of the grid. |
| `'dummy'` | `list[str]` | Dummy entries (disk patches, T<sub>eff</sub> = 0 or 1000 K), neither matched nor plotted, but listed in `'missing_file'` (model `dummy`). |
| `'invalid'` | `list[str]` | Entries that do not follow the SPAMMS naming convention of the grid (also reported in a warning). |
| `'tocompute_file'` | `Path` | `<output_name>_<grid>_tocompute.dat`: model atmospheres to compute with PRISMAS (entries inside the grid), one per line, sorted, without duplicates or header (e.g. the input of an HTCondor submission). |
| `'missing_file'` | `Path` | `<output_name>_<grid>_missing.dat`: every needed entry inside or outside the grid and the dummy entries. The entries are sorted by increasing T<sub>eff</sub>, then by log g, composition and microturbulence (not alphabetically, so that `T3500` comes before `T10000`). The two columns give the SPAMMS grid entry and the model atmosphere (`-` outside the grid, `dummy` for dummy entries), with `#` comment lines. |
| `'fig'` | `Figure \| None` | Figure of the needed entries on the grid (`None` if no entry is needed). |

**Raises:** `TypeError` for wrong types; `ValueError` for an unsupported grid, an empty `output_name`, no input file or repeated input file names; `FileNotFoundError`, `NotADirectoryError`, `IsADirectoryError` or `PermissionError` for invalid paths, a missing SPAMMS script or a catalog not installed; `RuntimeError` if SPAMMS fails for every input file (with the reason for each failure).

**Tutorial:** [`prismas_tutorial.ipynb`](../Tutorials/prismas_tutorial.ipynb), Sect. 2.1 — grid entries needed by SPAMMS.

<br>

### `rename_tars`
```python
rename_tars(
            tardir         : str | Path,
            grid           : str,
            vmic           : int | float,
            recursive      : bool = False,
            output_dir     : str | Path | None = None,
            rename_content : bool = True,
            keep_original  : bool = False,
            overwrite      : bool = False,
            dry_run        : bool = False,
            ncores         : int | None = None
    ) -> list[dict]
```
Renames the `.tar.gz` archives produced by `prismas.py` in HPC mode (`--opt 2`) to the names of modes 0 / 1. In HPC mode, `prismas.py` names each archive after its input model (e.g. `G30000g400v10.tar.gz`), without the microturbulence of the synthesis. In modes 0 / 1, the name is built from the stellar parameters (e.g. `T30000_G4.00_Z1.000_V10.tar.gz`). The function decodes the HPC names with the same decoders as the model catalogs. The microturbulence of the synthesis cannot be recovered from the HPC names, because `v` in TLUSTY names is the microturbulence of the model atmosphere. Therefore, it is a required input.

With `rename_content`, the inner folder and the five `.npy` files (`{name}/{name}_wave.npy`, ...) are also renamed, so that the result is identical to an output of `prismas.py` in modes 0 / 1. The archive is streamed member by member without extracting anything to disk. It is written to a temporary `.part` file and moved into place only when complete. Because the whole gzip stream is read, a corrupted or truncated archive (e.g. from a killed HTCondor job) is reported as `'error'` and never replaces any file.

The archives are processed in parallel threads. With `ncores=None`, the number of threads is tuned automatically. It starts at 2 and doubles while the throughput improves by ≥ 10 %, up to the number of cores allocated to the process (CPU affinity, `SLURM_CPUS_PER_TASK` / `OMP_NUM_THREADS`). The gzip layer uses ISA-L (package `isal`, a required dependency), which compresses substantially faster than `zlib`.

TLUSTY archives of different subgrids with the same T<sub>eff</sub>, log g and Z / Z<sub>☉</sub> (e.g. `G30000g300v10` and `BG30000g300v2`, in the overlap of OSTAR2002 and BSTAR2006) would receive the same name. In this case, both archives are kept, a warning is issued, and the subgrid tag is appended to each name (`T30000_G3.00_Z1.000_V10_OSTAR02.tar.gz` and `T30000_G3.00_Z1.000_V10_BSTAR06.tar.gz`), so that neither model replaces the other. Archives of the same subgrid with the same target (e.g. the same file in two subdirectories with `recursive`) are `'skipped'`, and the first one is kept. Archives already named as in modes 0 / 1, with or without a subgrid tag, are reported as `'done'`. Therefore, the function can be run several times on the same directory. A summary table is printed.

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `tardir` | `str \| Path` | — | Directory with the `.tar.gz` archives of HPC mode (`--numpydir` of `prismas.py`). |
| `grid` | `str` | — | Model grid: `'KC'`, `'KM'` or `'T'` (case-insensitive). |
| `vmic` | `int \| float` | — | Microturbulence of the synthesis (`--vmic` of `prismas.py`) [km/s]; non-negative, only its integer part is used. |
| `recursive` | `bool` | `False` | Also search the subdirectories of `tardir`. |
| `output_dir` | `str \| Path \| None` | `None` | Existing directory, different from `tardir`, where the renamed archives are written; `None` = each archive is renamed in its own directory. |
| `rename_content` | `bool` | `True` | Also rename the inner folder and `.npy` files (if `False`, only the `.tar.gz` file is renamed, which is fast but leaves the HPC names in its content). |
| `keep_original` | `bool` | `False` | Keep the original archive (if `False`, it is removed once the renamed archive has been written). |
| `overwrite` | `bool` | `False` | Overwrite renamed archives that already exist. |
| `dry_run` | `bool` | `False` | Only report the renaming, without touching any file. |
| `ncores` | `int \| None` | `None` | Number of archives processed in parallel threads, ≥ 1; `None` = self-tuned. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `archives` | `list[dict]` | Archives of the grid found in `tardir` (with HPC names or with names already in the format of modes 0 / 1), sorted by (`teff`, `logg`, `met`, `alpha`, `carbon`); each element is a dictionary with the keys below. Other files are ignored. |
| `[i]['source']` | `Path` | Original archive. |
| `[i]['target']` | `Path` | Renamed archive (the source itself for `'done'`). |
| `[i]['teff']` | `float` | Effective temperature [K]. |
| `[i]['logg']` | `float` | Surface gravity [log<sub>10</sub>(g / [cm s<sup>−2</sup>])]. |
| `[i]['met']` | `float` | [M/H] [dex] for `'KC'` / `'KM'`; Z / Z<sub>☉</sub> for `'T'`. |
| `[i]['alpha']` | `float` | Alpha enhancement [α/M] [dex] (`NaN` for `'T'`). |
| `[i]['carbon']` | `float` | Carbon abundance [C/M] [dex] (`NaN` except for `'KM'`). |
| `[i]['status']` | `str` | `'renamed'`, `'dry_run'` (would be renamed), `'done'` (already named as in modes 0 / 1), `'exists'` (target exists and `overwrite` is `False`), `'skipped'` (same target as another archive of the same subgrid) or `'error'` (unreadable archive or unwritable target). |
| `[i]['reason']` | `str` | Explanation for `'exists'`, `'skipped'` and `'error'`, and for the archives renamed with a subgrid tag (the other archive with the same name); `''` otherwise. |

**Raises:** `TypeError` for wrong types; `ValueError` for an unsupported grid, a negative or non-finite `vmic`, `ncores` < 1 or `output_dir` equal to `tardir`; `FileNotFoundError`, `NotADirectoryError` or `PermissionError` for invalid directories, or if the directory of the renamed archives cannot be written (unless `dry_run`).

**Tutorial:** [`prismas_tutorial.ipynb`](../Tutorials/prismas_tutorial.ipynb), Sect. 3.1 — renaming the archives of HPC runs.

---
<br>

## 4. Dependencies

| Package | Used for |
|---|---|
| `matplotlib` | Figure of the needed grid entries (`needed_models`). |
| `numpy` | Catalog columns and selection masks. |
| `tqdm` | Progress bar of the renaming (`rename_tars`). |
| `isal` | Fast gzip compression and decompression of the archives with ISA-L (`rename_tars`). |

`needed_models` also requires a local installation of SPAMMS, which is not a Python dependency of PANORAMA and is run with the Python interpreter of the current session. All the functions work offline.

---
<br>

## 5. Internal Structure

| Path | Content |
|---|---|
| `src/panorama/prismas.py` | Public functions, grouped in three sections: `MODELS`, `SPAMMS`, `ARCHIVES`. |
| `src/panorama/support/prismas/prismas_support.py` | Constants (`_CATALOG_CACHE`, `_PARAM_TOL`, `_SPAMMS_SCRIPTS`, `_SPAMMS_PHRASE`, `_DUMMY_TEFF`, `_TAR_BUFFER`) and helpers, in nine groups. `GRIDS`: registry of the supported grids, with their catalogs, naming patterns, decoders, criteria, file extensions and archive names and subgrid tags (`_grid_registry`). `VALIDATION`: grid codes (`_check_grid`), directories (`_check_directory`, shared by the three public functions, `_locate_files` and `_run_spamms`, and reused by `panorama.obs.fits_catalog`) and number of parallel workers (`_check_ncores`). `CATALOGS`: reading, decoding and caching of the model catalogs (`_read_catalog`). `DECODING`: model names (`_decode_model`, `_decode_kc`, `_decode_km`, `_decode_tlusty`, with `_signed`, `_km_value` and `_tlusty_metallicity`), SPAMMS grid entries and names of modes 0 / 1 (`_decode_spamms`, `_spamms_kc`, `_spamms_km`, `_spamms_tlusty`) and preferred TLUSTY subgrid (`_tlusty_subgrid_order`). `SELECTION`: validation and application of the selection criteria (`_check_criterion`, `_passes`), and matching and sorting keys (`_match_key`, `_sort_key`). `SPAMMS`: SPAMMS grid check of one input file (`_run_spamms`). `FIGURES`: needed entries on the grid nodes (`_plot_needed_models`). `FILES`: location of the model files (`_locate_files`). `ARCHIVES`: names of modes 0 / 1 (`_archive_name`), allocated cores (`_allocated_cores`, also used for the `-n` option of SPAMMS in `_run_spamms`) and parallel runs (`_run_parallel`), gzip backend (`_gzip_backend`) and streaming renaming of an archive (`_rename_member`, `_rewrite_tar`, `_rename_archive`). `TEXT`: formatting of the summary tables (`_format_value`, `_short_list`) and of the SPAMMS warnings and failures (`_message_block`, with an optional colored title). |
| `src/panorama/support/prismas/models_grids/` | Model catalogs (one model name per line, without extension): `KC_models.dat`, `KM_models.dat`, `T_OSTAR02+BSTAR06models.dat` (selection catalog of TLUSTY: BSTAR2006 from 15000 to 28000 K and OSTAR2002 from 27500 to 55000 K) and the full TLUSTY listings `T_OSTAR02_models.dat` and `T_BSTAR06_models.dat` (figure of `needed_models`). |
| `src/panorama/support/tex/tex_support.py` | Validation of paths (`_check_path`, used by `needed_models` and the directory and archive helpers), input and output files (`_check_input_file`, `_check_output_file`) and reading of the catalog files (`_read_object_names`), reused by the three public functions. |
| `src/panorama/support/units/units_support.py` | Validation of real numbers (`_check_real`), integers (`_check_integer`), boolean flags (`_check_bool`), strings (`_check_string`) and dictionaries (`_check_instance`), reused for the selection criteria, `vmic`, `ncores`, the TLUSTY temperatures, the grid codes, the model names and the flags of the public functions. |
| `src/panorama/support/spec/spec_support.py` | Validation of NumPy arrays (`_check_array`), reused by `_passes` and `_plot_needed_models`. |
| `src/panorama/support/package/package_style.py` | Terminal style shared by the whole package (see [Section 2.18 of the conventions](conventions_README.md#218-terminal-output)): category of the warnings of PANORAMA (`_PanoramaUserWarning`), displayed as `PANORAMA_UserWarning` and in color by the hooks that the package `__init__.py` installs, and colors of the summaries of `find_models`, `needed_models` and `rename_tars` (`_style`). |

---
<br>

## 6. Tutorial

The Jupyter notebook [`Tutorials/prismas_tutorial.ipynb`](../Tutorials/prismas_tutorial.ipynb) explains every function of the module, with one subsection per function. Each subsection gives the **physical background**, the **usage** of the function, a worked **example** and the **interpretation** of the results. The physical background covers model atmospheres in local thermodynamic equilibrium (LTE) and non-LTE, the Kurucz and TLUSTY grids and their overlap, SPAMMS patch models and gravity darkening, and the naming of PRISMAS archives. The examples cover:

* `find_models`: TLUSTY models of a PRISMAS run selected by ranges and lists of values, a low-metallicity model, alpha-enhanced Kurucz-Castelli models, and the copy of complete models from a *mock* local grid.
* `needed_models`: SPAMMS grid check of `input_SPAMMS.txt` (entries inside and outside the grid, dummy entries), the two output files and the figure of the needed entries on the grid.
* `rename_tars`: a dry run and the renaming (with content) of *mock* TLUSTY archives of HPC mode.

The SPAMMS input file is read from `Tutorials/data_and_results/prismas/data/`. The outputs are written to `Tutorials/data_and_results/prismas/results/`, together with the mock model files, archives and SPAMMS script, which are rebuilt at every run. To run the grid check with a local installation of SPAMMS, set the environment variable `SPAMMS_DIR` before launching Jupyter; otherwise, a *mock* SPAMMS script prints a fixed list of missing grid points. No internet access is needed.

```bash
pip install -e ".[tutorials]"         # PANORAMA + JupyterLab and PyQt6 (tutorial extras)
cd Tutorials
jupyter lab prismas_tutorial.ipynb    # Or: jupyter notebook prismas_tutorial.ipynb
```

---
<br>

## 7. References

* Abdul-Masih, M., Sana, H., Conroy, K. E. et al. 2020, *A&A*, 636, A59 — SPAMMS (Spectroscopic PAtch Model for Massive Stars).
* Castelli, F. & Kurucz, R. L. 2003, *IAUS*, 210, A20 — Kurucz-Castelli ATLAS9 ODFNEW model atmospheres (`'KC'`).
* Galán-Diéguez, D., Abdul-Masih, M., Allende Prieto, C. et al. 2026, *A&A*, 715, A80 — PRISMAS and its use with SPAMMS.
* Hunter, J. D. 2007, *CSE*, 9, 90 — `matplotlib`.
* Lanz, T. & Hubeny, I. 2003, *ApJS*, 146, 417 — TLUSTY OSTAR2002 grid (`'T'`).
* Lanz, T. & Hubeny, I. 2007, *ApJS*, 169, 83 — TLUSTY BSTAR2006 grid (`'T'`).
* Mészáros, Sz., Allende Prieto, C., Edvardsson, B. et al. 2012, *AJ*, 144, 120 — Kurucz-Mészáros ATLAS9 APOGEE model atmospheres (`'KM'`).
* von Zeipel, H. 1924, *MNRAS*, 84, 665 — gravity darkening (tutorial, Sect. 2).
