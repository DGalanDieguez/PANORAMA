# `panorama.spec` — Reading, Writing, Plotting, Cleaning and Normalization of Spectra

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT + citation](https://img.shields.io/badge/License-MIT%20%2B%20citation-yellow.svg)](../LICENSE)

> Reading and writing of 1D spectra in ASCII and FITS formats, interactive comparison with the diagnostic lines of OB stars, interactive removal of spectral regions, and automatic or interactive continuum normalization in the style of IRAF.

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

The `spec` module covers the first steps in the analysis of the observed spectra of (massive) stars, prior to any line measurement or model fitting:

* **Reading:** 1D spectra stored as ASCII tables, FITS binary tables or FITS images with WCS keywords are returned as `(wave, flux)` arrays with increasing wavelengths. The images may have linear, log<sub>10</sub> λ or ln λ scales (e.g. HERMES and IACOB spectra), and every file may be gzip-compressed.
* **Writing:** `(wave, flux)` arrays or spectrum files are written as ASCII tables or FITS binary tables, with optional header lines. The format is chosen from the extension, and the file may be gzip-compressed. Because every written file can be read back with `readspec`, the same function also converts between formats.
* **Plotting:** several spectra are displayed in one interactive window, together with the labeled diagnostic lines of O and B stars (H, He I, He II, C, N, O, Mg and Si). Check buttons show or hide each spectrum and the lines.
* **Cleaning:** wavelength spans that contain cosmic rays, telluric or interstellar features or bad pixels are selected with the mouse and removed. Every edit can be undone or redone, and the removed spans can be exported.
* **Normalization:** the continuum is fitted in the style of the IRAF `continuum` task, with cubic or linear splines, Legendre or Chebyshev polynomials, sample regions, pixel averaging and iterative sigma rejection. The fit runs in batch mode or in an interactive window with automatic and manual continua.

<br>

**Conventions shared by the module:**
* A **spectrum** is given either as a `(wave, flux)` tuple of 1D array-like objects with the same length, or as the path (`str` or `pathlib.Path`) to a spectrum file read with [`readspec`](#readspec).
* **Wavelengths** keep the units of the input spectrum (usually Å) and are never converted or corrected for the barycentric velocity (see [`bary_corr`](obs_README.md#bary_corr)). Plot axes are labeled in Å. The diagnostic lines of OB stars are drawn at rest-frame **air** wavelengths in Å. Spectra not corrected for the radial velocity v<sub>rad</sub> of the star therefore show their lines shifted by v<sub>rad</sub> / c · λ from the marks, where c is the speed of light.
* **Non-finite values:** `readspec` rejects non-finite wavelengths and keeps non-finite fluxes with a warning, and `writespec` does the same. `rmvspec` discards points with a non-finite wavelength or flux. In contrast, `normspec` discards only points with a non-finite wavelength. It keeps non-finite fluxes, but it never uses them as sample points. Both functions issue a warning when they discard points, and they sort the spectrum by wavelength if necessary.
* **Output spectra** are written with [`writespec`](#writespec) by every function of the module, including `rmvspec` and `normspec`. The extension of the output file, with an optional final `.gz`, selects the format. ASCII files (`.txt`, `.dat`, `.asc`, `.ascii`) contain two tab-separated columns after a `# wave flux` header line, which is also tab-separated. FITS files (`.fits`, `.fit`, `.fts`) contain a binary table with `WAVE` and `FLUX` columns. `normspec` adds header lines that describe the fit. Output directories are never created and must therefore exist.
* **Interactive functions** (`plotspec`, `rmvspec` and the interactive mode of `normspec`) require an interactive Matplotlib backend, e.g. `QtAgg` or `TkAgg` (`%matplotlib qt` in Jupyter). With a non-interactive backend (e.g. `Agg` or the inline backend), `plotspec` draws the figure without opening a window. With the inline backend of Jupyter, the figure is displayed in the notebook, but the check buttons do not respond. In contrast, `rmvspec` and `normspec` issue a `PANORAMA_RuntimeWarning` (a subclass of `RuntimeWarning`) and return immediately (see their descriptions). With an interactive backend, `rmvspec` and the interactive mode of `normspec` return when their window is closed, also in Jupyter.
* All functions validate their inputs before computing. They raise `TypeError` for wrong types, `FileNotFoundError` / `IsADirectoryError` / `NotADirectoryError` / `PermissionError` for invalid paths, and `ValueError` for invalid values, including empty or non-finite ones. `writespec` raises `FileExistsError` when it would replace a file without `overwrite=True`. Error messages state the meaning of the argument, its name and, when relevant, its unit (e.g. `Wavelength range 'wave_lim' must satisfy min < max. Got (4600.0, 4440.0).`).

---
<br>

## 2. Function Summary

### Spectra (`SPECTRA`)

| Function | Description |
|---|---|
| [`readspec`](#readspec) | Read a 1D spectrum file (ASCII or FITS, optionally gzip-compressed). |
| [`writespec`](#writespec) | Write a 1D spectrum to an ASCII or FITS file (optionally gzip-compressed). |
| [`plotspec`](#plotspec) | Plot one or several spectra with toggles and the diagnostic lines of OB stars, and return the figure. |
| [`rmvspec`](#rmvspec) | Remove regions of a spectrum interactively and return the cleaned spectrum. |
| [`normspec`](#normspec) | Fit the continuum of a spectrum and normalize it, automatically or interactively. |

---
<br>

## 3. Function Reference

The description of each function lists its arguments in an **Inputs** table and its outputs in a **Returns** table. It ends with a link to the section of the module tutorial that explains the physical background, usage and results of the function.

### `readspec`
```python
readspec(
         file : str | Path
    ) -> tuple[np.ndarray[float], np.ndarray[float]]
```
Reads a 1D spectrum file and returns its wavelength and flux arrays. The format is chosen from the file extension, and a final `.gz` is accepted:

* **ASCII** (`.txt`, `.dat`, `.asc`, `.ascii`): the file contains two or more columns separated by whitespace, commas or semicolons. The first two columns are the wavelength and the flux. Optional extra columns may contain text, and their presence triggers a warning. Lines starting with `#` and empty lines are ignored. Non-numeric lines before the first data line, such as column names (e.g. `wavelength flux`), are skipped with a warning. Every data line must have the same number of columns.
* **FITS** (`.fits`, `.fit`, `.fts`): every extension is first searched for a binary table with wavelength and flux columns (`WAVE` / `WAVELENGTH` / `LAMBDA` / `LAM` and `FLUX` / `INTENSITY` / `FLX` / `SPEC` / `FLAMBDA` / `COUNTS` / `CTS`, case-insensitive). Tables without these columns are skipped. If no such table is found, the spectrum is read from an image with WCS keywords (`CRVAL1`, `CDELT1` or `CD1_1`, and `CRPIX1`). This image is the primary HDU or, if the primary HDU is empty, the first image extension with data. For multi-dimensional images (e.g. flux + error, IRAF multispec), the first row is used. A missing `CRPIX1` is interpreted as pixel 1, following the FEROS / IRAF convention.
* **Logarithmic scales:** `readspec` recognizes log<sub>10</sub> λ values flagged by `DC-FLAG = 1` (IRAF), a `CTYPE1` ending in `-LOG` (FITS standard; Greisen et al. 2006), and ln λ values in files with `log` in their name (e.g. HERMES `*_log_merged_cf.fits` spectra). The name check is needed because the headers of these files do not flag the logarithmic scale.

Descending wavelength scales (e.g. negative `CDELT1`) are reversed. Every file written by [`writespec`](#writespec) can be read back, because both functions use the same extensions. Each format is read by a private function (`_read_ascii` or `_read_fits`; see [Section 5](#5-internal-structure)) that returns only the raw arrays. `readspec` then applies the generic checks to all formats.

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `file` | `str \| Path` | — | Spectrum file (ASCII or FITS, optionally `.gz`). |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `wave` | `np.ndarray[float]` | Wavelengths, strictly increasing [units of the file, usually Å]. |
| `flux` | `np.ndarray[float]` | Fluxes (same length as `wave`; non-finite values kept, with a warning). |

**Raises:** `TypeError` if `file` is not a path; `FileNotFoundError`, `IsADirectoryError` or `PermissionError` for invalid paths; `ValueError` if the extension of the file is not supported or the file does not contain a valid spectrum (no data, missing WCS keywords, arrays of different lengths, non-finite or non-monotonic wavelengths, e.g. overlapping echelle orders); `RuntimeError` if the file cannot be read for any other reason (e.g. a corrupt FITS file).

**Tutorial:** [`spec_tutorial.ipynb`](../Tutorials/spec_tutorial.ipynb), Sect. 1.1 — reading 1D spectra.

<br>

### `writespec`
```python
writespec(
          spec        : tuple[np.ndarray[float], np.ndarray[float]] | list[np.ndarray[float]] | str | Path,
          output_file : str | Path,
          overwrite   : bool = False,
          header      : str | None = None
    ) -> Path
```
Writes a 1D spectrum and returns the path of the file. The format is chosen from the extension of `output_file` (case-insensitive), and a final `.gz` produces a gzip-compressed file (e.g. `HD886.fits.gz`):

* **ASCII** (`.txt`, `.dat`, `.asc`, `.ascii`): the file starts with `#` header lines, which contain the lines of `header` (if given) and the column names `wave` and `flux`. Two tab-separated columns with the wavelength and the flux follow. Wavelengths are written with `%.12g` and fluxes with `%.10g`, so that absolute fluxes (~10<sup>−15</sup>) retain their precision. Non-finite fluxes are written as `nan` or `inf`.
* **FITS** (`.fits`, `.fit`, `.fts`): the file contains an empty primary HDU and a binary table extension `SPECTRUM` with the `float64` columns `WAVE` and `FLUX`. The lines of `header` (if given) are stored as `COMMENT` cards of the extension and must contain only ASCII characters. No units (`TUNITn`) are written, because wavelengths keep the units of the input.

The supported extensions are those accepted by [`readspec`](#readspec), so that every written file can be read back. A spectrum file given as `spec` is converted to the format of `output_file` (e.g. `writespec("HD886.fits", "HD886.txt")`). Descending wavelength arrays are reversed, and repeated or unsorted wavelengths are rejected. Non-finite fluxes are kept with a warning. An existing file is replaced only with `overwrite=True`. [`rmvspec`](#rmvspec) and [`normspec`](#normspec) write their output spectra with this function and replace the previous file, because they save repeatedly from their interactive windows.

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `spec` | `tuple[np.ndarray[float], np.ndarray[float]] \| list[np.ndarray[float]] \| str \| Path` | — | Spectrum to write: `(wave, flux)` tuple, `[wave, flux]` list or spectrum file (format conversion). |
| `output_file` | `str \| Path` | — | Output spectrum file: ASCII (`.txt`, `.dat`, `.asc`, `.ascii`) or FITS (`.fits`, `.fit`, `.fts`), optionally followed by `.gz`. Its directory must exist. |
| `overwrite` | `bool` | `False` | Replace `output_file` if it already exists. |
| `header` | `str \| None` | `None` | Text stored with the spectrum (e.g. a description of its processing): one `#` line per line of the text (ASCII, given without the `#`) or one `COMMENT` card per line (FITS, ASCII characters only). `None` = no extra lines. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `output_file` | `Path` | Path of the written spectrum file. |

**Raises:** `TypeError` for wrong types; `ValueError` if the spectrum is not valid (arrays not 1D, of different lengths, empty, with non-finite or non-monotonic wavelengths), the extension of `output_file` is not supported, or `header` contains non-ASCII characters for a FITS file; `IsADirectoryError`, `FileNotFoundError` or `NotADirectoryError` for an invalid `output_file`; `FileExistsError` if `output_file` exists and `overwrite` is `False`; `RuntimeError` if the file cannot be written for any other reason (e.g. no write permission). Spectrum files raise the exceptions of [`readspec`](#readspec).

**Tutorial:** [`spec_tutorial.ipynb`](../Tutorials/spec_tutorial.ipynb), Sect. 1.5 — writing spectra.

<br>

### `plotspec`
```python
plotspec(
         spec       : list[tuple[np.ndarray[float], np.ndarray[float]] | str | Path] | tuple[np.ndarray[float], np.ndarray[float]] | str | Path,
         wave_lim   : tuple[float, float] | None = None,
         show_lines : bool = True,
         show       : bool = True
    ) -> Figure
```
Plots one or several spectra in an interactive window, with a check button per spectrum to show or hide it. Spectrum files are labeled with their file name without extension, and `(wave, flux)` tuples as `Spectrum N`, where N is their position in the list. Duplicated labels receive a ` (k)` suffix, where k is a counter.

If `show_lines` is `True`, the function draws the 40 diagnostic lines of O and B stars inside the wavelength range of the spectra. These are the Balmer lines, the He I and He II lines, and the C, N, O, Mg and Si lines used in spectral classification (Walborn & Fitzpatrick 1990; Gray & Corbally 2009; Sota et al. 2011). They are drawn as dotted vertical lines with labels at the bottom of the axes. The lines are colored by species, with H I in red, He I in blue and He II in purple. The metal lines are colored by element, with C in brown, N in orange, O in cyan, Mg in olive and Si in green. The labels follow their lines when zooming or panning in wavelength and stay at the bottom when zooming in flux. An additional check button, `Lines (OB-type stars)`, shows or hides all the lines. The lines are drawn at their rest wavelengths, and blends are labeled by their main component (e.g. `He I+II 4026`, and `C III 4650` for C III 4647-4651).

The figure is returned without being saved, and it can be saved with [`savefig_pkl`](tex_README.md#savefig_pkl). It keeps a reference to the check buttons, so that they remain responsive while the figure is open. With a non-interactive backend, the figure is drawn, but no window is opened. With the inline backend of Jupyter, the figure is displayed in the notebook, but the check buttons do not respond.

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `spec` | `list[tuple[np.ndarray[float], np.ndarray[float]] \| str \| Path] \| tuple[np.ndarray[float], np.ndarray[float]] \| str \| Path` | — | A spectrum (`(wave, flux)` tuple or spectrum file) or a non-empty list of them. |
| `wave_lim` | `tuple[float, float] \| None` | `None` | Wavelength range `(min, max)` displayed [units of the spectra]; the flux axis is scaled to the points inside this range. `None` = automatic limits. |
| `show_lines` | `bool` | `True` | Draw and label the diagnostic lines of OB stars. |
| `show` | `bool` | `True` | Display the figure with `plt.show()`. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `fig` | `Figure` | `matplotlib` figure with the spectra and the check buttons. |

**Raises:** `TypeError` if `spec` or one of its items has the wrong type, `wave_lim` is not a pair of real numbers, or `show_lines` or `show` is not a boolean; `ValueError` if `spec` is an empty list, a spectrum is not valid or `wave_lim` is not a finite range with min < max. Spectrum files raise the exceptions of [`readspec`](#readspec).

**Tutorial:** [`spec_tutorial.ipynb`](../Tutorials/spec_tutorial.ipynb), Sect. 1.4 — comparing spectra with the diagnostic lines of OB stars.

<br>

### `rmvspec`
```python
rmvspec(
        spec        : tuple[np.ndarray[float], np.ndarray[float]] | list[np.ndarray[float]] | str | Path,
        output_file : str | Path | None = None,
        wave_lim    : tuple[float, float] | None = None,
        autosave    : bool = True,
        show_lines  : bool = True
    ) -> tuple[np.ndarray[float], np.ndarray[float]]
```
Opens an interactive window to remove regions of a spectrum. Spans are selected by dragging with the left mouse button, which marks them in red, and are removed with `r`. Removed points remain visible in light gray, and every edit can be undone or redone. The zoom is preserved after every removal, and the diagnostic lines of OB stars are drawn as in [`plotspec`](#plotspec). The keys of the tool take priority over Matplotlib's shortcuts, which otherwise remain active (`o` zoom, `p` pan, `q` close, arrows back / forward). No global Matplotlib setting is modified. Points with a non-finite wavelength or flux are discarded with a warning, and the spectrum is sorted by wavelength if necessary.

The cleaned spectrum is returned when the window is closed. If `autosave` is `True` and `output_file` is given, the spectrum is also written at that moment with [`writespec`](#writespec), unless it has not changed since the last save. With a non-interactive backend, a `PANORAMA_RuntimeWarning` is issued, and the figure is closed without saving. The spectrum is then returned unmodified, restricted to `wave_lim`.

In the table below, `<stem>` is `output_file` without its extension and without `.gz`, e.g. `results/HD36822_clean` for `results/HD36822_clean.fits.gz`.

| Key | Action |
|---|---|
| mouse drag | Select a span (red). |
| `r` | Remove all selected spans. |
| `x` / `c` | Discard the last selected span / clear all selected spans. |
| `a` | Restore all removed points. |
| `u` / `U` | Undo the last edit / redo. |
| `g` | Toggle the grid. |
| `l` | Show / hide the OB-type star lines (replaces Matplotlib's log-scale toggle in this window). |
| `h` | Print the keyboard help. |
| `s` / `S` | Save the cleaned spectrum to `output_file` (with `writespec`) / save it together with the figure as `<stem>.png` and its `<stem>.pkl` copy (see [`savefig_pkl`](tex_README.md#savefig_pkl)). |
| `d` / `D` | Export the merged removed spans to `<stem>_rmvspans.txt` / the pending selected spans to `<stem>_selectedspans.txt` (columns `wave_min`, `wave_max`). |

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `spec` | `tuple[np.ndarray[float], np.ndarray[float]] \| list[np.ndarray[float]] \| str \| Path` | — | Spectrum to clean: `(wave, flux)` tuple, `[wave, flux]` list or spectrum file. |
| `output_file` | `str \| Path \| None` | `None` | File where the cleaned spectrum is written with [`writespec`](#writespec) (ASCII or FITS, chosen from its extension, optionally `.gz`); exported spans and figures are written in the same directory. Its directory must exist. `None` = nothing written. |
| `wave_lim` | `tuple[float, float] \| None` | `None` | Wavelength range `(min, max)` displayed and cleaned [units of the spectrum]; points outside it are excluded from the tool and from the returned spectrum. `None` = whole spectrum. |
| `autosave` | `bool` | `True` | Write the cleaned spectrum to `output_file` when the window is closed (if it changed since the last save). |
| `show_lines` | `bool` | `True` | Draw and label the diagnostic lines of OB stars (toggled with `l`). |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `wave_clean` | `np.ndarray[float]` | Wavelengths of the kept points [units of the spectrum]. |
| `flux_clean` | `np.ndarray[float]` | Fluxes of the kept points. |

**Raises:** `TypeError` for wrong types; `IsADirectoryError`, `FileNotFoundError` or `NotADirectoryError` for an invalid `output_file`; `ValueError` if the spectrum or `wave_lim` is not valid, fewer than two finite points remain inside `wave_lim`, or the extension of `output_file` is not supported by `writespec` (checked before the window opens). Spectrum files raise the exceptions of [`readspec`](#readspec). Errors that occur while saving from the window (e.g. permissions, or repeated wavelengths, which `writespec` rejects) are printed instead of raised.

**Tutorial:** [`spec_tutorial.ipynb`](../Tutorials/spec_tutorial.ipynb), Sect. 1.2 — removing bad regions.

<br>

### `normspec`
```python
normspec(
         spec        : tuple[np.ndarray[float], np.ndarray[float]] | list[np.ndarray[float]] | str | Path,
         output_file : str | Path | None = None,
         wave_lim    : tuple[float, float] | None = None,
         function    : str = "spline3",
         order       : int = 1,
         sample      : str | list[tuple[float, float]] | tuple[float, float] | None = "*",
         naverage    : int = 1,
         low_reject  : float = 2.,
         high_reject : float = 0.,
         niterate    : int = 10,
         grow        : float = 1.,
         output_type : str = "ratio",
         replace     : bool = False,
         markrej     : bool = True,
         interactive : bool = True
    ) -> tuple[np.ndarray[float], np.ndarray[float] | None]
```
Fits the continuum of a spectrum as the IRAF `continuum` / `icfit` tasks do (Tody 1986, 1993). Sample points are taken from the wavelength ranges in `sample` by combining `naverage` consecutive pixels into each point, and the groups never cross region borders. The function is then fitted to these points by least squares. Points with residuals below −`low_reject` · rms or above `high_reject` · rms are rejected, where rms is the root mean square of the residuals. The points within `grow` sample points of them are also rejected, and the function is refitted. This procedure is repeated up to `niterate` times or until no new points are rejected. Rejected points remain rejected, and the rms uses N − 1 degrees of freedom, where N is the number of sample points used in the fit. The output spectrum is computed from the final continuum, and ratios where the continuum is ≤ 0 are set to NaN, with a warning. The default values (`low_reject = 2`, `high_reject = 0`) are suited to absorption-line spectra. If some spline pieces contain no sample points (e.g. gaps between sample regions), the knots are moved to quantiles of the sample points, with a warning, so that the Schoenberg-Whitney conditions hold (Schoenberg & Whitney 1953).

The output spectrum is written with [`writespec`](#writespec), which chooses the format (ASCII or FITS) from the extension of `output_file`, and it replaces the previous file. The fit is described in `#` lines before the `wave` / `flux` column names (ASCII) or in `COMMENT` cards (FITS). Non-finite output fluxes are written as they are, with a warning. With `interactive=False`, the continuum is fitted, saved (if `output_file` is given) and returned. This mode is suited to batch processing.

With `interactive=True`, a window with two panels opens. The upper panel shows the spectrum, the sample regions and points, the rejected and deleted points and the continuum, and the lower panel shows the output spectrum. The status line of the window and the header of `output_file` always describe the continuum shown, even if a later fit fails. Matplotlib's keyboard shortcuts are disabled in this window, whereas the toolbar buttons remain active. With a non-interactive backend, a `PANORAMA_RuntimeWarning` is issued, and nothing is written. The initial automatic fit is then returned and, with the inline backend of Jupyter, displayed in the notebook. With an interactive backend, the function returns when the window is closed, also in Jupyter / IPython.

| Key | Action |
|---|---|
| `f` | Fit the continuum with the current parameters. |
| `+` / `-` | Increase / decrease the order. |
| `1` / `3` | Linear / cubic spline. |
| `l` / `c` | Legendre / Chebyshev polynomial. |
| `s` + `s` | Mark a sample region (press `s` at both ends); the first region replaces the whole-spectrum sample. |
| `t` | Reset the sample to the whole spectrum. |
| `d` / `u` | Delete / undelete the sample point nearest to the cursor. |
| left-click / right-click | Add a manual continuum point / remove it. |
| `enter` | Fit a cubic spline through the manual points (manual continuum, extrapolated outside them). |
| `r` | Reset to the initial parameters. |
| `w` | Save the output spectrum to `output_file` (with `writespec`). |
| `q` / `?` | Close the window / print the controls. |

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `spec` | `tuple[np.ndarray[float], np.ndarray[float]] \| list[np.ndarray[float]] \| str \| Path` | — | Spectrum to normalize: `(wave, flux)` tuple, `[wave, flux]` list or spectrum file. |
| `output_file` | `str \| Path \| None` | `None` | Output file, written with [`writespec`](#writespec) (ASCII or FITS, chosen from its extension, optionally `.gz`) with a header describing the fit; written with `w` in interactive mode and automatically otherwise. Its directory must exist. `None` = nothing written. |
| `wave_lim` | `tuple[float, float] \| None` | `None` | Wavelength range `(min, max)` normalized [units of the spectrum]; points outside it are excluded from the fit and from the returned spectrum. `None` = whole spectrum. |
| `function` | `str` | `"spline3"` | Continuum function: `"spline3"` (cubic spline), `"spline1"` (linear spline), `"legendre"` or `"chebyshev"`. |
| `order` | `int` | `1` | Number of spline pieces of equal length, or number of polynomial terms (degree + 1); ≥ 1. |
| `sample` | `str \| list[tuple[float, float]] \| tuple[float, float] \| None` | `"*"` | Wavelength ranges used in the fit [units of the spectrum]: `"*"` or `None` (whole spectrum), an IRAF range string (e.g. `"4000:4090,4150:4300"`), a list of `(min, max)` tuples or a single `(min, max)` tuple. |
| `naverage` | `int` | `1` | Number of consecutive pixels combined into each sample point: average if positive, median if negative; non-zero. |
| `low_reject` | `float` | `2.` | Rejection limit below the fit [rms units]; ≥ 0, 0 disables it. |
| `high_reject` | `float` | `0.` | Rejection limit above the fit [rms units]; ≥ 0, 0 disables it. |
| `niterate` | `int` | `10` | Maximum number of rejection iterations; ≥ 1. |
| `grow` | `float` | `1.` | Rejection growing radius [sample points; pixels if `naverage = 1`]; ≥ 0, only its integer part is used. |
| `output_type` | `str` | `"ratio"` | Output spectrum: `"ratio"` (flux / continuum), `"difference"` (flux − continuum), `"fit"` (continuum) or `"data"` (flux); unique abbreviations are accepted (e.g. `"r"`, `"di"`). |
| `replace` | `bool` | `False` | Replace the rejected and deleted pixels with the fit before computing the `"ratio"`, `"difference"` and `"data"` outputs. |
| `markrej` | `bool` | `True` | Mark the rejected points in the interactive window. |
| `interactive` | `bool` | `True` | Open the interactive window (`True`), or fit, save and return without a window (`False`). |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `wave` | `np.ndarray[float]` | Wavelengths (inside `wave_lim`, if given) [units of the spectrum]. |
| `result` | `np.ndarray[float] \| None` | Output spectrum (`output_type`) of the last continuum fitted (automatic or manual); `None` if no continuum could be fitted in interactive mode. |

**Raises:** `TypeError` for wrong types; `IsADirectoryError`, `FileNotFoundError` or `NotADirectoryError` for an invalid `output_file`; `ValueError` for invalid values (unknown `function` or `output_type`, ambiguous abbreviation, `order` < 1, `naverage` = 0, negative rejection limits or `grow`, malformed `sample` or sample regions outside the spectrum, extension of `output_file` not supported by `writespec`), fewer than two points inside `wave_lim`, or, in non-interactive mode, a continuum that cannot be fitted (e.g. fewer sample points than free coefficients) or written (e.g. repeated wavelengths); `RuntimeError` if, in non-interactive mode, `output_file` cannot be written for any other reason (e.g. no write permission). Spectrum files raise the exceptions of [`readspec`](#readspec). Errors that occur while saving from the window are printed instead of raised.

**Tutorial:** [`spec_tutorial.ipynb`](../Tutorials/spec_tutorial.ipynb), Sect. 1.3 — continuum normalization.

---
<br>

## 4. Dependencies

| Package | Used for |
|---|---|
| `astropy` | Reading and writing FITS files (`readspec`, `writespec`). |
| `matplotlib` | Interactive windows and figures (`plotspec`, `rmvspec`, `normspec`). |
| `numpy` | Spectra, ASCII output (`writespec`), sample points and numerical operations. |
| `scipy` | Least-squares splines and the cubic spline of the manual continuum (`normspec`). |
| `PyQt6` (optional) | Qt backend for the interactive windows (`rmvspec`, `normspec`, `plotspec`); installed with the `tutorials` extra (`pip install -e ".[tutorials]"`). Any other interactive Matplotlib backend can also be used. |

The figures saved by `rmvspec` (`S` key) use [`savefig_pkl`](tex_README.md#savefig_pkl) from the `tex` module.

---
<br>

## 5. Internal Structure

| Path | Content |
|---|---|
| `src/panorama/spec.py` | Public functions, in one section: `SPECTRA`. |
| `src/panorama/support/spec/spec_support.py` | Input validation shared by the public functions (`_check_array`, 1D by default or with any number of dimensions, also reused by `obs` and `prismas`; `_check_wave_lim`, `_prepare_spectrum`, `_load_spectrum`, `_check_fit_parameters`) and merging of overlapping wavelength ranges (`_merge_ranges`); keyboard handling of the interactive windows (`_take_keyboard`, `_release_keyboard`, `_check_interactive_backend`) and drawing of the OB-type star lines (`_draw_spectral_lines`); the supported extensions (`_ASCII_EXTENSIONS`, `_FITS_EXTENSIONS`) and the format of a spectrum file chosen from them (`_split_spectrum_name`, `_spectrum_file_format`, used by `readspec`, `writespec`, `rmvspec` and `normspec`); the readers of `readspec` (`_read_ascii`, `_read_fits`, `_read_fits_table`, `_read_fits_image`); the callback of the check buttons of `plotspec` (`_SpectrumToggle`, connected through its `_on_clicked` method); the window of `rmvspec` (`_InteractiveSpectrumCleaner`, run with `_run`); the messages of the interactive tools, with the prefixes `[rmvspec]` and `[normspec]` (`_tool_message`), and their colored keyboard help (`_style_help`); and the continuum fitting of `normspec` (`_parse_sample`, `_sample_points`, `_fit_function`, `_fit_continuum`, `_pixel_mask`, `_output_spectrum`; `_ContinuumFit`, whose `_fit`, `_fit_manual` and `_save` methods are also called by `normspec` and by the window; `_InteractiveNormalization`, run with `_run`). Every method of these classes is private (leading underscore). |
| `src/panorama/support/tex/tex_support.py` | Validation of the path and file arguments, shared with the other modules: paths (`_check_path`, used by the spectrum readers), input files (`_check_input_file`, used by `readspec`) and output files (`_check_output_file`, used by `writespec`, `rmvspec` and `normspec`). |
| `src/panorama/support/units/units_support.py` | Validation of scalar real numbers (`_check_real`), integers (`_check_integer`), boolean flags (`_check_bool`), strings (`_check_string`) and objects of a given class (`_check_instance`, for the figures and keymaps of the interactive tools), shared with the other modules. These functions validate the wavelength limits, the sample regions, the continuum-fit parameters, the file headers and the flags of the public functions. |
| `src/panorama/support/spec/spec_OBlines.py` | Diagnostic lines of OB stars (`_OB_LINES`: rest-frame air wavelength [Å] and species of each line) and their colors (`_LINE_COLORS`), used by `plotspec` and `rmvspec`. |
| `src/panorama/support/package/package_style.py` | Terminal style shared by the whole package (see [Section 2.18 of the conventions](conventions_README.md#218-terminal-output)): categories of the warnings of PANORAMA (`_PanoramaUserWarning`, `_PanoramaRuntimeWarning`), displayed as `PANORAMA_UserWarning` and `PANORAMA_RuntimeWarning` and in color by the hooks that the package `__init__.py` installs, colors of the messages of the interactive tools (`_style`, through `_tool_message` and `_style_help`), and the `stacklevel` that points the warnings of the continuum fit to the line of the user (`_caller_stacklevel`, used by `_fit_function`, `_fit_continuum` and `_output_spectrum`). |

**Adding a spectrum format.** Each format is read by a private function of `spec_support.py` that takes the path of the file and returns the raw `(wave, flux)` arrays. `readspec` then performs the generic checks (1D arrays, equal lengths, finite wavelengths, ordering) for every format. A new format requires the following elements:

1. its extensions, as a constant in the `INIT` section of `spec_support.py` (like `_ASCII_EXTENSIONS` and `_FITS_EXTENSIONS`);
2. a reading function (like `_read_ascii`), which raises `ValueError` for invalid content (any other exception is chained to a `RuntimeError` with the file name);
3. a branch for the new extensions in `_spectrum_file_format` and in `readspec`, and, if the files must also be written, in `writespec`.

Instrument-specific variants of a FITS layout, e.g. of a pipeline that stores the spectrum in a different way, are to be added to `_read_fits` as additional reading functions. These functions are tried before `_read_fits_table` and `_read_fits_image`.

---
<br>

## 6. Tutorial

The Jupyter notebook [`Tutorials/spec_tutorial.ipynb`](../Tutorials/spec_tutorial.ipynb) explains every function of the module, with one subsection per function. The subsections follow the order of a typical analysis, in which a spectrum is read, cleaned, normalized, compared and written. Each subsection gives the **physical background** of the function, its **usage**, a worked **example** and the **interpretation** of the results. The physical background covers how spectra are recorded and stored, the continuum and equivalent widths, and the diagnostic lines of OB stars. The notebook treats the following topics:

* `readspec`: three spectra in different formats, with their wavelength and velocity sampling (linear vs. ln λ scales).
* `rmvspec`: removal of bad regions (cosmic rays, telluric lines, artifacts) around He I 4471, Mg II 4481, He II 4542 and the Si III triplet.
* `normspec`: continuum normalization of a HERMES spectrum with recommended parameters (each with the reason for its value), a figure of the fitted continuum and the effect of a 1 % continuum error on the equivalent width of He I 4471.
* `plotspec`: comparison of three B stars with the diagnostic lines (temperature and rotation from the He, Si and Mg lines).
* `writespec`: lossless FITS (gzip-compressed, with the normalization history) and ASCII outputs, checked by reading them back.

The notebook reads three spectra from `Tutorials/data_and_results/spec/data/`. The first is a merged HERMES spectrum (Mercator telescope) of AR Cas. It is not normalized and is stored as a FITS image on a ln λ scale (`01179148_HRF_OBJ_ext_CosmicsRemoved_log_merged_cf.fits`). The other two are normalized spectra from the IACOB spectroscopic database (Simón-Díaz et al. 2011): HD 886 as a FITS image (`HD886_20160709_050356_M_V85000.fits`) and HD 36822 as an ASCII file (`HD36822_20111109_015842_M_V85000_RV.ascii`). They are distributed with the repository for demonstration purposes. Outputs are written to `Tutorials/data_and_results/spec/results/`. No internet access is needed.

**Interactive mode:** the flag `INTERACTIVE` in the first code cell selects how the notebook runs, and the kernel must be restarted after changing it. With `INTERACTIVE = False` (default), the inline backend is used. `rmvspec` then returns the spectrum unmodified with a warning, and `normspec` runs in batch mode, so that the notebook runs from top to bottom without interaction. With `INTERACTIVE = True`, the interactive windows of `rmvspec`, `normspec` and `plotspec` open as Qt windows (`%matplotlib qt`). This mode requires a display and PyQt6, which is installed with the `tutorials` extra.

```bash
pip install -e ".[tutorials]"         # PANORAMA + JupyterLab and PyQt6 (tutorial extras)
cd Tutorials
jupyter lab spec_tutorial.ipynb       # Or: jupyter notebook spec_tutorial.ipynb
```

---
<br>

## 7. References

* Astropy Collaboration, Price-Whelan, A. M., Lim, P. L. et al. 2022, *ApJ*, 935, 167 — `astropy` (FITS input/output of `readspec` and `writespec`).
* Gray, R. O. & Corbally, C. J. 2009, *Stellar Spectral Classification* (Princeton University Press) — diagnostic lines of OB stars (`plotspec`, `rmvspec`).
* Greisen, E. W., Calabretta, M. R., Valdes, F. G. et al. 2006, *A&A*, 446, 747 — FITS spectral coordinates, logarithmic wavelength scales (`readspec`).
* Hunter, J. D. 2007, *CSE*, 9, 90 — `matplotlib`.
* Pence, W. D., Chiappetti, L., Page, C. G. et al. 2010, *A&A*, 524, A42 — the FITS standard (`readspec`, `writespec`).
* Raskin, G., van Winckel, H., Hensberge, H. et al. 2011, *A&A*, 526, A69 — the HERMES spectrograph (tutorial spectra).
* Schoenberg, I. J. & Whitney, A. 1953, *Trans. Amer. Math. Soc.*, 74, 246 — conditions for least-squares splines (`normspec`).
* Simón-Díaz, S., Castro, N., Garcia, M. et al. 2011, *BSRSL*, 80, 514 — the IACOB spectroscopic database (tutorial spectra).
* Sota, A., Maíz Apellániz, J., Walborn, N. R. et al. 2011, *ApJS*, 193, 24 — spectral classification of O stars (`plotspec`, `rmvspec`).
* Tody, D. 1986, *Proc. SPIE*, 627, 733 — the IRAF system (`normspec`).
* Tody, D. 1993, *ASP Conf. Ser.*, 52, 173 — IRAF in the nineties (`normspec`).
* Virtanen, P., Gommers, R., Oliphant, T. E. et al. 2020, *Nature Methods*, 17, 261 — `scipy` (splines of `normspec`).
* Walborn, N. R. & Fitzpatrick, E. L. 1990, *PASP*, 102, 379 — spectral atlas of OB stars (`plotspec`, `rmvspec`).
