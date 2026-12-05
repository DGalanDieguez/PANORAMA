# `panorama.obs` — Observation Planning and Timing

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT + citation](https://img.shields.io/badge/License-MIT%20%2B%20citation-yellow.svg)](../LICENSE)

> Coordinates, barycentric corrections, exposure times and SNR, FITS observing logs, night and annual visibility, periodic events and orbital phases, telescope pointing and the BinarAlt planning interface.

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

`obs` supports the preparation, execution and bookkeeping of the spectroscopic monitoring of (massive) stars. It gives special attention to periodic systems, such as eclipsing and spectroscopic binaries and pulsating stars. The module covers the following topics:

* **Coordinates:** angular separations and position angles, and a position in decimal, sexagesimal and Galactic coordinates.
* **Time:** barycentric and heliocentric radial-velocity corrections, and the Julian Date (JD), modified JD (MJD), heliocentric JD (HJD) and barycentric JD in the TDB time scale (BJD<sub>TDB</sub>) of the observations.
* **Signal-to-noise:** exposure time needed for a target signal-to-noise ratio (SNR), SNR for a new exposure time, and SNR of co-added spectra.
* **Data:** CSV catalog of the FITS files of an observing campaign, with their header metadata and barycentric corrections.
* **Visibility:** Sun and Moon ephemerides of a night, altitude of several targets along a night (StarAlt-like plot), and altitude and observable hours of a target on every night of a period.
* **Periodic objects:** upcoming eclipses or events at any other phase and their observability, phases at given times, and phase coverage of an observing run.
* **Observations:** azimuth, elevation, airmass, hour and parallactic angles of a target, and the **BinarAlt** browser-based planning interface.

<br>

**Conventions shared by the module:**
* **Coordinates** (`coords`, `targets`) are accepted as:
  * a string: `"05:35:17.3 -05:23:28"`, `"05h35m17.3s -05d23m28s"`, `"05 35 17.3 -05 23 28"` (as copied from SIMBAD) or `"83.82208 -5.39111"`;
  * a tuple or list `(RA, Dec)` whose elements use the same notations (`("05 35 17.3", "-05 23 28")`, `("83.82208", "-5.39111")`), plain numbers (`[83.82208, -5.39111]`) or `astropy` quantities (`(5.5881389 * u.hourangle, -5.39111 * u.deg)`);
  * a dictionary with `'ra'` (or `'right_ascension'`) and `'dec'` (or `'declination'`), and optional `'unit'` and `'frame'` keys;
  * a `SkyCoord` object (ICRS unless another frame is given).

  Right ascension (RA) values with `:` or `h` are read in hours. Plain numbers, decimal strings and `d`-style strings are read in degrees unless explicit units are given. The declination (Dec) is always read in degrees.
* **Observatories** (`observatory`) are given by a pre-defined code (case-insensitive) — `"OT"`, `"ORM"`, `"CAHA"`, `"OHP"`, `"LASILLA"`, `"PARANAL"`, `"SAAO"`, `"MAUNAKEA"` — or by a dictionary with `'longitude'` [deg, East +], `'latitude'` [deg, North +], `'elevation'` [m], `'timezone'` (IANA name, e.g. `"Atlantic/Canary"`) and an optional `'name'`.
* Times are in UTC unless stated otherwise. **Nights** are identified by the date on which they start. Their local (true solar) midnight, at the lower culmination of the Sun, is searched around the mean local midnight (00:00 UTC of the next day minus longitude / 15 h). This choice selects the correct night at every longitude.
* **Night definitions** are the same in every function:
  * Sunset and sunrise occur with the upper limb of the Sun on the visible horizon, i.e. with the center of the Sun at −(0.833 + 0.02933 √h)°, where h is the elevation of the observatory in meters. The term −0.833° corresponds to the sea-level sunset and combines the solar semidiameter with the standard refraction. The term 0.02933 √h ° = 1.76′ √h is the dip of the horizon seen from that elevation. The resulting sunset altitude is, e.g., −2.27° at the ORM and the OT.
  * The civil, nautical and astronomical twilights end when the geometric center of the Sun reaches −6°, −12° and −18°, without the dip of the horizon. The dip is not applied because the brightness of the sky depends on the depth of the Sun below the local horizontal plane and not on the visible horizon.
  * **Dark time** is the time with the Sun below −18°. A target is **observable** during dark time when its altitude is ≥ `min_alt`.
  * The crossings of these altitude limits are interpolated linearly between grid points, with a 2-min grid in `visibility` and `obs_phase_night` and a 5-min grid in `annual_visibility`. Durations and windows therefore do not depend on the grid and agree between functions to a few seconds.
* Periods are in days. The reference epoch of a periodic object is given as a BJD<sub>TDB</sub> (`bjd0`), an HJD in UTC (`hjd0`) or a JD in UTC (`jd0`), in this order of priority. If several are given, the first one is used and a warning is issued. The epoch is always converted to BJD<sub>TDB</sub> at that instant, and phases and events are computed in BJD<sub>TDB</sub>. The same epoch thus gives the same results in any of the three time stamps. HJD values follow the classical convention, in UTC.
* Angles (altitudes, azimuths, separations) are in degrees, velocities in km/s, exposure times in seconds and the Moon illumination in percent (0–100). Altitudes are geometric, i.e. without atmospheric refraction, and the airmass is computed as sec z, where z is the zenith distance.
* File arguments (inputs and outputs) accept a `str` or a `pathlib.Path`. Output directories are never created, so they must exist beforehand.
* Plotting functions take a `show` argument and return the figure in `'fig'`, so that it can be saved afterward (e.g. with [`savefig_pkl`](tex_README.md#savefig_pkl)).
* All functions validate their inputs before computing. They raise `TypeError` for wrong types, `FileNotFoundError` / `IsADirectoryError` / `NotADirectoryError` / `PermissionError` for invalid paths, and `ValueError` for invalid values. Invalid values include empty or non-finite ones, as well as coordinates, observatories or times that cannot be parsed. Error messages name the physical quantity, the argument and its unit (e.g. `Observatory longitude 'observatory['longitude']' must lie in [-180, 180] (in deg, East positive). Got 200.0.`).

---
<br>

## 2. Function Summary

### Coordinates (`COORDINATES`)

| Function | Description |
|---|---|
| [`sky_dist`](#sky_dist) | Angular separation and position angle between two positions. |
| [`coord_info`](#coord_info) | Decimal, sexagesimal and Galactic coordinates of a position. |

<br>

### Time (`TIME`)

| Function | Description |
|---|---|
| [`bary_corr`](#bary_corr) | Barycentric and heliocentric RV corrections, and JD, MJD, HJD and BJD<sub>TDB</sub> of the observations. |

<br>

### Signal-to-noise (`SIGNAL-TO-NOISE`)

| Function | Description |
|---|---|
| [`estimate_exposure`](#estimate_exposure) | Exposure time needed to reach a target SNR. |
| [`estimate_SNR`](#estimate_snr) | SNR expected for a new exposure time. |
| [`combine_SNR`](#combine_snr) | SNR of the optimal combination of several spectra. |

<br>

### Data (`DATA`)

| Function | Description |
|---|---|
| [`fits_catalog`](#fits_catalog) | CSV catalog of the FITS files of an instrument, with header metadata and barycentric corrections. |

<br>

### Visibility (`VISIBILITY`)

| Function | Description |
|---|---|
| [`night_info`](#night_info) | Sunset, twilights, midnight, sunrise, night and dark time, LST and Moon of a night. |
| [`visibility`](#visibility) | Altitude of one or several targets along a night, with the night events (plot). |
| [`annual_visibility`](#annual_visibility) | Altitude and observable dark hours of a target on every night of a period (plot). |

<br>

### Periodic objects (`PERIODIC OBJECTS`)

| Function | Description |
|---|---|
| [`periodic_event`](#periodic_event) | Next periodic events (eclipses, quadratures...) and their observability. |
| [`obs_phase`](#obs_phase) | Phases of a periodic object at given times. |
| [`obs_phase_night`](#obs_phase_night) | Phases covered on each night of an observing run (plot). |

<br>

### Observations (`OBSERVATIONS`)

| Function | Description |
|---|---|
| [`telescope_pointing`](#telescope_pointing) | Azimuth, elevation, airmass, hour and parallactic angles of a target (plot). |
| [`binaralt`](#binaralt) | BinarAlt observation-planning interface, launched in the web browser. |

---
<br>

## 3. Function Reference

Each function lists its arguments in an **Inputs** table and its outputs in a **Returns** table. It ends with a link to the section of the module tutorial that explains its physical background, usage and results. For functions that return a dictionary, the first row of the **Returns** table is the dictionary itself, and the following rows are its keys. The keys of a nested dictionary are written as `'outer'[name]['key']`.

### `sky_dist`
```python
sky_dist(
         coords1 : str | tuple[str | float, str | float] | list[str | float] | dict | SkyCoord,
         coords2 : str | tuple[str | float, str | float] | list[str | float] | dict | SkyCoord
    ) -> dict[str, float]
```
Computes the angular separation between two positions and the position angle of the second one with respect to the first, measured from North through East. The separation is computed with the Vincenty formula, which is accurate at all separations. If the positions are given in different frames, `coords2` is transformed into the frame of `coords1`. The function is typically used to check for visual companions or contaminating sources within the fiber or slit aperture, or to match targets between catalogs.

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `coords1` | `str \| tuple[str \| float, str \| float] \| list[str \| float] \| dict \| SkyCoord` | — | Reference position. |
| `coords2` | `str \| tuple[str \| float, str \| float] \| list[str \| float] \| dict \| SkyCoord` | — | Second position. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `results_dict` | `dict[str, float]` | Dictionary with the keys below. |
| `'arcsec'` | `float` | Angular separation [arcsec]. |
| `'deg'` | `float` | Angular separation [deg]. |
| `'pa'` | `float` | Position angle of `coords2` with respect to `coords1`, from North through East [deg, in [0, 360)]. |

**Raises:** `TypeError` for unsupported types and `ValueError` for empty or unparsable coordinates.

**Tutorial:** [`obs_tutorial.ipynb`](../Tutorials/obs_tutorial.ipynb), Sect. 1.2 — angular separation and position angle.

<br>

### `coord_info`
```python
coord_info(
           coords : str | tuple[str | float, str | float] | list[str | float] | dict | SkyCoord
    ) -> dict[str, float | str]
```
Expresses a position in ICRS decimal degrees, in sexagesimal notation and in Galactic coordinates. Coordinates given in another frame are first transformed into ICRS. OB stars are strongly concentrated toward the Galactic plane. Therefore, a large absolute Galactic latitude |b| for an OB star of known distance can indicate a runaway origin (Blaauw 1961).

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `coords` | `str \| tuple[str \| float, str \| float] \| list[str \| float] \| dict \| SkyCoord` | — | Target coordinates. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `results_dict` | `dict[str, float \| str]` | Dictionary with the keys below. |
| `'ra'` | `float` | Right ascension (ICRS) [deg]. |
| `'dec'` | `float` | Declination (ICRS) [deg]. |
| `'ra_hms'` | `str` | Right ascension as `hh:mm:ss.ss`. |
| `'dec_dms'` | `str` | Declination as `±dd:mm:ss.s`. |
| `'l'` | `float` | Galactic longitude [deg, in [0, 360)]. |
| `'b'` | `float` | Galactic latitude [deg, in [−90, 90]]. |

**Raises:** `TypeError` for unsupported types and `ValueError` for empty or unparsable coordinates.

**Tutorial:** [`obs_tutorial.ipynb`](../Tutorials/obs_tutorial.ipynb), Sect. 1.1 — equatorial and Galactic coordinates.

<br>

### `bary_corr`
```python
bary_corr(
          coords      : str | tuple[str | float, str | float] | list[str | float] | dict | SkyCoord,
          observatory : str | dict,
          obstime     : str | datetime | Time | list[str | datetime | Time],
          exptime     : int | float | list[int | float] | None = None,
          rv          : int | float | list[int | float] | None = None
    ) -> dict[str, SkyCoord | Observer | np.ndarray | list[str] | float]
```
Computes the barycentric and heliocentric radial-velocity corrections of one or several observations with `astropy`. If `exptime` is given, the corrections are evaluated at mid-exposure. The function also returns the JD, MJD, HJD (UTC) and BJD<sub>TDB</sub> of each observation. BJD<sub>TDB</sub> is the recommended time stamp for time-series analysis (Eastman et al. 2010). Measured velocities are corrected as rv<sub>bary</sub> = rv + v<sub>bary</sub> + rv v<sub>bary</sub> / c, where c is the speed of light. To first order, a spectrum is moved to the barycentric frame with λ<sub>bary</sub> = λ<sub>obs</sub> (1 + v<sub>bary</sub> / c). The correction reaches ~30 km/s from the orbital motion of the Earth plus ~0.5 km/s from its rotation, and it changes by up to ~0.1 km/s per hour. The mid-exposure time therefore matters for long exposures. Many reduction pipelines already apply the correction or store it in the header. Before correcting, the header must be checked to avoid applying the correction twice.

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `coords` | `str \| tuple[str \| float, str \| float] \| list[str \| float] \| dict \| SkyCoord` | — | Target coordinates. |
| `observatory` | `str \| dict` | — | Observatory code or dictionary. |
| `obstime` | `str \| datetime \| Time \| list[str \| datetime \| Time]` | — | Start of the exposure(s) [UTC], e.g. `DATE-OBS`. |
| `exptime` | `int \| float \| list[int \| float] \| None` | `None` | Exposure time(s) [s]; one value for all observations or one per observation; non-negative. |
| `rv` | `int \| float \| list[int \| float] \| None` | `None` | Measured (topocentric) radial velocity(ies) [km/s]; one value for all or one per observation. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `results_dict` | `dict[str, SkyCoord \| Observer \| np.ndarray \| list[str] \| float]` | Dictionary with the keys below; the arrays have one value per observation. |
| `'coords'` | `SkyCoord` | Input coordinates converted to a `SkyCoord` object. |
| `'observatory'` | `Observer` | Observatory object (location and timezone). |
| `'obstime'` | `list[str]` | Times at which the correction is evaluated (mid-exposure if `exptime` is given), as `YYYY-MM-DD HH:MM:SS.sss` [UTC]. |
| `'jd'` | `np.ndarray[float]` | Julian Dates [UTC]. |
| `'mjd'` | `np.ndarray[float]` | Modified Julian Dates, MJD = JD − 2400000.5 [UTC]. |
| `'hjd'` | `np.ndarray[float]` | Heliocentric Julian Dates [UTC]. |
| `'bjd_tdb'` | `np.ndarray[float]` | Barycentric Julian Dates [TDB]. |
| `'v_bary'` | `np.ndarray[float]` | Barycentric radial-velocity correction [km/s]. |
| `'v_helio'` | `np.ndarray[float]` | Heliocentric radial-velocity correction [km/s]. |
| `'rv_bary'` | `np.ndarray[float] \| float` | Barycentric radial velocities (`rv` corrected) [km/s]; `NaN` if `rv` is not given. |

**Raises:** `TypeError` for wrong types and `ValueError` for unparsable coordinates, observatories or times, non-finite values, negative exposure times or lists whose length differs from `obstime`.

**Tutorial:** [`obs_tutorial.ipynb`](../Tutorials/obs_tutorial.ipynb), Sect. 2.1 — barycentric corrections and time stamps.

<br>

### `estimate_exposure`
```python
estimate_exposure(
                  snr_init   : int | float,
                  t_init     : int | float,
                  snr_target : int | float
    ) -> float
```
Computes the exposure time needed to reach a target SNR in the photon-noise (source-dominated) regime. In this regime, SNR ∝ √t, and therefore t<sub>final</sub> = t<sub>init</sub> (SNR<sub>target</sub> / SNR<sub>init</sub>)<sup>2</sup>. The sky background and the dark current lower the SNR but keep its √t dependence. In contrast, for faint targets or short exposures the read-out noise dominates, and the SNR grows faster than √t, up to SNR ∝ t. The time is then overestimated if `t_init` is shorter than the resulting exposure and underestimated if it is longer. The reference exposure should be taken under similar conditions of airmass, seeing, Moon and instrument setup. The function is the inverse of [`estimate_SNR`](#estimate_snr).

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `snr_init` | `int \| float` | — | SNR of a reference exposure; positive. |
| `t_init` | `int \| float` | — | Exposure time of the reference exposure [any time unit, e.g. s]; positive. |
| `snr_target` | `int \| float` | — | Desired SNR; positive. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `t_final` | `float` | Exposure time needed to reach `snr_target` [same units as `t_init`]. |

**Raises:** `TypeError` if any input is not a real number and `ValueError` if any input is not finite or not positive.

**Tutorial:** [`obs_tutorial.ipynb`](../Tutorials/obs_tutorial.ipynb), Sect. 3.1 — exposure time and SNR.

<br>

### `estimate_SNR`
```python
estimate_SNR(
             snr_init : int | float,
             t_init   : int | float,
             t_final  : int | float
    ) -> float
```
Computes the SNR for a new exposure time in the photon-noise regime, SNR<sub>final</sub> = SNR<sub>init</sub> √(t<sub>final</sub> / t<sub>init</sub>). The sky background and the dark current keep the √t dependence. In the read-out-noise dominated regime (faint targets, short exposures), the SNR grows faster than √t, so the SNR is underestimated if `t_final` is longer than `t_init` and overestimated if it is shorter. The function is the inverse of [`estimate_exposure`](#estimate_exposure).

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `snr_init` | `int \| float` | — | SNR of a reference exposure; positive. |
| `t_init` | `int \| float` | — | Exposure time of the reference exposure [any time unit]; positive. |
| `t_final` | `int \| float` | — | New exposure time [same units as `t_init`]; positive. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `snr_final` | `float` | Expected SNR for `t_final` [dimensionless]. |

**Raises:** `TypeError` if any input is not a real number and `ValueError` if any input is not finite or not positive.

**Tutorial:** [`obs_tutorial.ipynb`](../Tutorials/obs_tutorial.ipynb), Sect. 3.1 — exposure time and SNR.

<br>

### `combine_SNR`
```python
combine_SNR(
            snr_list : list[int | float] | tuple[int | float, ...] | np.ndarray
    ) -> float
```
Computes the SNR of the inverse-variance (1/σ<sup>2</sup>) weighted co-addition of spectra with the same continuum level and independent noise, SNR<sub>comb</sub> = √(Σ SNR<sub>i</sub><sup>2</sup>). Thus, N spectra of equal SNR give a combined SNR of SNR √N. An unweighted average of spectra with different SNR gives a lower value. In that case, the result is an upper limit.

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `snr_list` | `list[int \| float] \| tuple[int \| float, ...] \| np.ndarray` | — | SNR of each spectrum; finite and positive values. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `snr_comb` | `float` | SNR of the combined spectrum [dimensionless]. |

**Raises:** `TypeError` if `snr_list` is not a list, tuple or array or contains non-real values, and `ValueError` if it is empty or contains non-finite or non-positive values.

**Tutorial:** [`obs_tutorial.ipynb`](../Tutorials/obs_tutorial.ipynb), Sect. 3.2 — co-adding spectra.

<br>

### `fits_catalog`
```python
fits_catalog(
             folder      : str | Path,
             instrument  : str,
             output_file : str | Path = "fits_catalog.csv"
    ) -> pd.DataFrame
```
Scans a folder recursively for the reduced spectra of an instrument (e.g., HERMES: `*_HRF_OBJ_ext_CosmicsRemoved_log_merged_cf.fit*`), reads their headers and writes one row per file. The rows are sorted by observing night and file name. Exposures taken before the instrument split hour (e.g., 10 UTC for HERMES) are assigned to the night that started on the previous date. The airmass is read from `AIRMASS` or, if this keyword is absent, computed from the telescope altitude as sec z. The barycentric correction is computed for every file with [`bary_corr`](#bary_corr) at mid-exposure (`DATE-OBS` + `EXPTIME` / 2), from the header `RA` and `DEC` [deg] and the instrument site. If these keywords are missing, the barycentric values are `NaN` and a warning is issued. A missing `EXPTIME` is taken as 0 s. A warning is issued for each unreadable file, which is skipped. An existing `output_file` is overwritten, also with a warning.

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `folder` | `str \| Path` | — | Root directory scanned recursively. |
| `instrument` | `str` | — | Instrument (case-insensitive); currently `"HERMES"` (Mercator, ORM). |
| `output_file` | `str \| Path` | `"fits_catalog.csv"` | Output `.csv` file (its directory must exist). |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `df` | `pd.DataFrame` | Catalog with one row per FITS file (also written to `output_file`), with the columns `file`, `telescope`, `instrument`, `object`, `ra`, `dec`, `airmass`, `exptime_s`, `filter`, `date_obs`, `night_obs`, `time_obs`, `obstime` (mid-exposure, UTC), `jd`, `mjd`, `hjd`, `bjd_tdb`, `v_bary_kms` and `v_helio_kms`. Missing header values are `N/A`, except the object name, which is `Not specified`. Missing barycentric values are `NaN`. |

**Raises:** `TypeError` for wrong types; `FileNotFoundError`, `NotADirectoryError`, `IsADirectoryError` or `PermissionError` for invalid paths; `ValueError` if `instrument` is empty or not supported, or `output_file` is not a `.csv` file.

**Tutorial:** [`obs_tutorial.ipynb`](../Tutorials/obs_tutorial.ipynb), Sect. 4.1 — observing log of FITS files.

<br>

### `night_info`
```python
night_info(
           observatory : str | dict,
           night       : str | datetime | Time | None = None
    ) -> dict[str, Observer | str | float | None]
```
Computes the Sun and Moon ephemerides of an observing night. The Sun ephemerides are sunset and sunrise, the end and start of the civil (−6°), nautical (−12°) and astronomical (−18°) twilights, and local midnight. They also include the night length (sunset to sunrise), the dark time (Sun below −18°) and the local sidereal time (LST) at midnight. Objects with RA ≈ LST transit at midnight. Sunset and sunrise are defined with the Sun's center at −(0.833 + 0.02933 √h)°, which includes the dip of the horizon at the elevation h [m] of the observatory (e.g. −2.27° at the ORM; see the conventions above). The Moon ephemerides are its illumination, altitude, rise and set. Moonrise and moonset are reported only if they happen during the night, as in [`visibility`](#visibility). Bright time, with a Moon illumination ≳ 50–70 % and the Moon above the horizon, is usually sufficient for high-SNR spectroscopy of bright OB stars, whereas faint targets require dark or gray time.

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `observatory` | `str \| dict` | — | Observatory code or dictionary. |
| `night` | `str \| datetime \| Time \| None` | `None` | Night, identified by its start date (`"YYYY-MM-DD"`); `None` = night starting on the current UTC date. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `results_dict` | `dict[str, Observer \| str \| float \| None]` | Dictionary with the keys below; event times are `YYYY-MM-DD HH:MM:SS` [UTC], or `None` if the event does not happen. |
| `'observatory'` | `Observer` | Observatory object (location and timezone). |
| `'night'` | `str` | Night of observation (`YYYY-MM-DD`). |
| `'utc_offset'` | `float` | Local time − UTC at midnight, with daylight saving time [h] (`NaN` if it cannot be computed). |
| `'sunset'` | `str \| None` | Sunset (Sun at −(0.833 + 0.02933 √h)°, with the dip of the horizon). |
| `'civil_evening'` | `str \| None` | End of the evening civil twilight (Sun at −6°). |
| `'nautical_evening'` | `str \| None` | End of the evening nautical twilight (Sun at −12°). |
| `'astro_evening'` | `str \| None` | End of the evening astronomical twilight (Sun at −18°). |
| `'midnight'` | `str \| None` | Local (true solar) midnight (the Sun's lower culmination on the local meridian). |
| `'astro_morning'` | `str \| None` | Start of the morning astronomical twilight (Sun at −18°). |
| `'nautical_morning'` | `str \| None` | Start of the morning nautical twilight (Sun at −12°). |
| `'civil_morning'` | `str \| None` | Start of the morning civil twilight (Sun at −6°). |
| `'sunrise'` | `str \| None` | Sunrise (Sun at −(0.833 + 0.02933 √h)°, with the dip of the horizon). |
| `'night_hours'` | `float` | Night length, sunset to sunrise [h] (`NaN` in polar day or night). |
| `'dark_hours'` | `float` | Dark time, between the astronomical twilights [h] (0.0 if the Sun never reaches −18°; 24.0 if it stays below −18° all day). |
| `'lst_midnight'` | `str` | Local sidereal time at midnight (`hh:mm:ss`). |
| `'moon_illumination'` | `float` | Illuminated fraction of the Moon at midnight [%]. |
| `'moon_alt_midnight'` | `float` | Altitude of the Moon at midnight [deg]. |
| `'moonrise'` | `str \| None` | Moonrise within the night (`None` if the Moon does not rise between sunset and sunrise). |
| `'moonset'` | `str \| None` | Moonset within the night (`None` if the Moon does not set between sunset and sunrise). |

**Raises:** `TypeError` for wrong types and `ValueError` if the observatory or `night` cannot be parsed.

**Tutorial:** [`obs_tutorial.ipynb`](../Tutorials/obs_tutorial.ipynb), Sect. 5.1 — ephemerides of an observing night.

<br>

### `visibility`
```python
visibility(
           targets     : dict | str | tuple[str | float, str | float] | list[str | float] | SkyCoord,
           observatory : str | dict,
           night       : str | datetime | Time | None = None,
           min_alt     : int | float | u.Quantity = 30,
           show        : bool = True
    ) -> dict[str, Observer | str | float | np.ndarray | dict | Figure]
```
Plots the altitude of one or several targets against UTC from sunset to sunrise, with an airmass axis, the altitude of the Moon and the `min_alt` limit. The altitude is sampled on a 2-min grid. Sunset and sunrise are defined with the dip of the horizon, as in [`night_info`](#night_info). In polar day or night, the plot covers ±12 h around midnight. The day plus civil twilight, the nautical twilight and the astronomical twilight are shaded without gaps between the areas, and the Sun events are marked at the top of the plot. A table below the legend gives the times of the night events, the night length and the dark time. For each target, the function returns the time of maximum altitude, the observable window and its duration, and the separation from the Moon at midnight. The observable window is the dark time with altitude ≥ `min_alt`, interpolated between grid points. A dictionary is read as a single target (named `'Target'`) when all its keys are coordinate keys (`'ra'`, `'dec'`, `'right_ascension'`, `'declination'`, `'unit'`, `'frame'`), and as `{name: coordinates}` otherwise. The airmass sec z is accurate to ~1 % for z < 70°.

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `targets` | `dict \| str \| tuple[str \| float, str \| float] \| list[str \| float] \| SkyCoord` | — | Coordinates of one target, or `{name: coordinates}` for several. |
| `observatory` | `str \| dict` | — | Observatory code or dictionary. |
| `night` | `str \| datetime \| Time \| None` | `None` | Night (start date); `None` = night starting on the current UTC date. |
| `min_alt` | `int \| float \| u.Quantity` | `30` | Minimum altitude [deg, in [0, 90]] (30° ≈ airmass 2). |
| `show` | `bool` | `True` | Display the figure with `plt.show()`. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `results_dict` | `dict[str, Observer \| str \| float \| np.ndarray \| dict \| Figure]` | Dictionary with the keys below. |
| `'observatory'` | `Observer` | Observatory object (location and timezone). |
| `'night'` | `str` | Night of observation (`YYYY-MM-DD`). |
| `'times'` | `np.ndarray[str]` | UTC times of the 2-min grid (`YYYY-MM-DD HH:MM`), from sunset to sunrise. |
| `'moon_alt'` | `np.ndarray[float]` | Altitude of the Moon along the grid [deg]. |
| `'moon_illumination'` | `float` | Illuminated fraction of the Moon at midnight [%]. |
| `'events'` | `dict[str, str \| None]` | Same event keys as `night_info` (`'sunset'` ... `'moonset'`); each value is its UTC time (`YYYY-MM-DD HH:MM`, rounded to the minute), or `None` if it does not happen within the plotted night. |
| `'night_hours'` | `float` | Night length, sunset to sunrise [h] (as in `night_info`). |
| `'dark_hours'` | `float` | Dark time, between the astronomical twilights [h] (as in `night_info`). |
| `'targets'` | `dict[str, dict]` | Dictionary keyed by target name (`name`; `'Target'` for a single unnamed target); each value is a dictionary with the keys below. |
| `'targets'[name]['altitude']` | `np.ndarray[float]` | Altitude along the grid [deg]. |
| `'targets'[name]['airmass']` | `np.ndarray[float]` | Airmass sec z along the grid (`NaN` below the horizon). |
| `'targets'[name]['transit']` | `str` | UTC time of maximum altitude within the night (`YYYY-MM-DD HH:MM`). |
| `'targets'[name]['max_alt']` | `float` | Maximum altitude within the night [deg]. |
| `'targets'[name]['start']` | `str \| None` | UTC time at which the target becomes observable (dark time and altitude ≥ `min_alt`; `None` if never observable). |
| `'targets'[name]['end']` | `str \| None` | UTC time at which the target stops being observable (dark time and altitude ≥ `min_alt`; `None` if never observable). |
| `'targets'[name]['hours']` | `float` | Dark time with altitude ≥ `min_alt` [h]. |
| `'targets'[name]['moon_sep']` | `float` | Separation from the Moon at midnight [deg]. |
| `'fig'` | `Figure` | The `matplotlib` visibility figure. |

**Raises:** `TypeError` for wrong types and `ValueError` for unparsable coordinates, observatories or nights, empty target names, or `min_alt` not finite or outside [0, 90]°.

**Tutorial:** [`obs_tutorial.ipynb`](../Tutorials/obs_tutorial.ipynb), Sect. 5.2 — altitude of targets along a night.

<br>

### `annual_visibility`
```python
annual_visibility(
                  coords      : str | tuple[str | float, str | float] | list[str | float] | dict | SkyCoord,
                  observatory : str | dict,
                  start_date  : str | datetime | Time | None = None,
                  n_nights    : int = 365,
                  min_alt     : int | float | u.Quantity = 30,
                  show        : bool = True
    ) -> dict[str, SkyCoord | Observer | list[str] | np.ndarray | str | int | Figure]
```
Computes the altitude and the observable dark hours of a target on each night of a period. Each night is sampled every 5 min from mean local noon to the next mean local noon, and the crossings are interpolated linearly. The hours therefore agree with [`visibility`](#visibility) and [`night_info`](#night_info) to a few seconds. The upper panel shows the maximum altitude in dark time and the altitude at local midnight. The lower panel shows the observable hours and the total dark time. Both panels show the Moon illumination at local midnight. The date axis runs from `start_date` to `start_date` + `n_nights` days, i.e. to the morning after the last night, and both limits are labeled. The function is typically used to choose the semester of a proposal and to estimate how many epochs of a binary can be secured. With 365 nights, the computation takes about 20 s.

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `coords` | `str \| tuple[str \| float, str \| float] \| list[str \| float] \| dict \| SkyCoord` | — | Target coordinates. |
| `observatory` | `str \| dict` | — | Observatory code or dictionary. |
| `start_date` | `str \| datetime \| Time \| None` | `None` | First night (`"YYYY-MM-DD"`); `None` = night starting on the current UTC date. |
| `n_nights` | `int` | `365` | Number of consecutive nights; positive. |
| `min_alt` | `int \| float \| u.Quantity` | `30` | Minimum altitude [deg, in [0, 90]]. |
| `show` | `bool` | `True` | Display the figure with `plt.show()`. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `results_dict` | `dict[str, SkyCoord \| Observer \| list[str] \| np.ndarray \| str \| int \| Figure]` | Dictionary with the keys below; the arrays have one value per night. |
| `'coords'` | `SkyCoord` | Input coordinates converted to a `SkyCoord` object. |
| `'observatory'` | `Observer` | Observatory object (location and timezone). |
| `'nights'` | `list[str]` | Nights (`YYYY-MM-DD`). |
| `'hours'` | `np.ndarray[float]` | Dark hours with the target above `min_alt` [h]. |
| `'dark_hours'` | `np.ndarray[float]` | Total dark time [h] (0.0 without dark time). |
| `'alt_midnight'` | `np.ndarray[float]` | Altitude of the target at local midnight, i.e. at the Sun's lower culmination on the local meridian [deg]. |
| `'max_alt'` | `np.ndarray[float]` | Maximum altitude of the target during dark time [deg] (`NaN` without dark time). |
| `'moon_illumination'` | `np.ndarray[float]` | Illuminated fraction of the Moon at local midnight [%]. |
| `'best_night'` | `str` | Night with the most observable hours (the first one in case of ties). |
| `'n_observable'` | `int` | Number of nights with at least 1 observable hour. |
| `'fig'` | `Figure` | The `matplotlib` figure (altitude and observable-hours panels). |

**Raises:** `TypeError` for wrong types and `ValueError` for unparsable coordinates, observatories or dates, `n_nights` not positive, or `min_alt` not finite or outside [0, 90]°.

**Tutorial:** [`obs_tutorial.ipynb`](../Tutorials/obs_tutorial.ipynb), Sect. 5.3 — visibility over a semester or a year.

<br>

### `periodic_event`
```python
periodic_event(
               coords      : str | tuple[str | float, str | float] | list[str | float] | dict | SkyCoord,
               period      : int | float,
               observatory : str | dict,
               bjd0        : int | float | None = None,
               hjd0        : int | float | None = None,
               jd0         : int | float | None = None,
               start_time  : str | datetime | Time | None = None,
               n_events    : int = 10,
               min_alt     : int | float | u.Quantity = 30,
               phase       : int | float = 0.
    ) -> dict[str, SkyCoord | float | Observer | str | list[str | float | bool | int]]
```
Predicts the upcoming events of the linear ephemeris T(E) = T<sub>0</sub> + (phase + E) P, where T<sub>0</sub> is the reference epoch, E the cycle number and P the period. The function also determines whether each event is observable, i.e. whether it occurs in dark time with the target above `min_alt`. The ephemeris is linear in BJD<sub>TDB</sub>, whatever the time stamp of the reference epoch. Therefore, `bjd0`, `hjd0` or `jd0` is converted to BJD<sub>TDB</sub> at that instant. Each event is then converted to the UTC time at which its light reaches the observatory. The uncertainty of the predictions grows as σ<sub>T</sub>(E) ≈ √(σ<sub>T<sub>0</sub></sub><sup>2</sup> + E<sup>2</sup> σ<sub>P</sub><sup>2</sup>), where σ<sub>T<sub>0</sub></sub> and σ<sub>P</sub> are the uncertainties of T<sub>0</sub> and P.

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `coords` | `str \| tuple[str \| float, str \| float] \| list[str \| float] \| dict \| SkyCoord` | — | Target coordinates. |
| `period` | `int \| float` | — | Period [d]; positive. |
| `observatory` | `str \| dict` | — | Observatory code or dictionary. |
| `bjd0` | `int \| float \| None` | `None` | Reference epoch of phase 0 [BJD<sub>TDB</sub>]; highest priority. One of `bjd0`, `hjd0` and `jd0` is required. |
| `hjd0` | `int \| float \| None` | `None` | Reference epoch of phase 0 [HJD, UTC]; used if `bjd0` is not given. |
| `jd0` | `int \| float \| None` | `None` | Reference epoch of phase 0 [JD, UTC]; used if neither `bjd0` nor `hjd0` is given. |
| `start_time` | `str \| datetime \| Time \| None` | `None` | Start of the search [UTC]; `None` = now. |
| `n_events` | `int` | `10` | Number of events; positive. |
| `min_alt` | `int \| float \| u.Quantity` | `30` | Minimum altitude [deg, in [0, 90]]. |
| `phase` | `int \| float` | `0.` | Phase of the events, in [0, 1): 0 primary eclipse, 0.5 secondary eclipse (circular orbits), 0.25/0.75 quadratures. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `results_dict` | `dict[str, SkyCoord \| float \| Observer \| str \| list[str \| float \| bool \| int]]` | Dictionary with the keys below; the lists have one value per event. |
| `'coords'` | `SkyCoord` | Input coordinates converted to a `SkyCoord` object. |
| `'period'` | `float` | Period [d] (input value). |
| `'bjd0'` | `float` | Reference epoch [BJD<sub>TDB</sub>]. |
| `'hjd0'` | `float` | Reference epoch [HJD, UTC]. |
| `'jd0'` | `float` | Reference epoch [JD, UTC]. |
| `'phase'` | `float` | Phase of the events (input value). |
| `'observatory'` | `Observer` | Observatory object (location and timezone). |
| `'start_time'` | `str` | Start of the search (`YYYY-MM-DD HH:MM:SS` UTC). |
| `'cycles'` | `list[int]` | Cycle number E of each event, counted from the reference epoch. |
| `'events'` | `list[str]` | Times of the events (`YYYY-MM-DD HH:MM:SS` UTC). |
| `'events_bjd'` | `list[float]` | Times of the events [BJD<sub>TDB</sub>]. |
| `'events_hjd'` | `list[float]` | Times of the events [HJD, UTC]. |
| `'events_jd'` | `list[float]` | Times of the events [JD, UTC]. |
| `'observable'` | `list[bool]` | `True` if the event happens in dark time (Sun below −18°) with the target above `min_alt`. |
| `'altitude'` | `list[float]` | Altitude of the target at each event [deg]. |

**Raises:** `TypeError` for wrong types and `ValueError` for non-finite or out-of-range values, a missing reference epoch, or unparsable coordinates, observatories or times. A `PANORAMA_UserWarning` is issued if several reference epochs are given.

**Tutorial:** [`obs_tutorial.ipynb`](../Tutorials/obs_tutorial.ipynb), Sect. 6.1 — predicting eclipses and other events.

<br>

### `obs_phase`
```python
obs_phase(
          coords      : str | tuple[str | float, str | float] | list[str | float] | dict | SkyCoord,
          period      : int | float,
          observatory : str | dict,
          times       : str | datetime | Time | list[str | datetime | Time],
          bjd0        : int | float | None = None,
          hjd0        : int | float | None = None,
          jd0         : int | float | None = None
    ) -> dict[str, SkyCoord | float | Observer | list]
```
Computes the phase φ = ((t − T<sub>0</sub>) mod P) / P of a periodic object of period P at one or several times t, with t and the reference epoch T<sub>0</sub> in BJD<sub>TDB</sub>. The reference epoch can be given as `bjd0`, `hjd0` or `jd0`, in this order of priority. It is converted to BJD<sub>TDB</sub> at that instant, so that the three time stamps give the same phases.

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `coords` | `str \| tuple[str \| float, str \| float] \| list[str \| float] \| dict \| SkyCoord` | — | Target coordinates. |
| `period` | `int \| float` | — | Period [d]; positive. |
| `observatory` | `str \| dict` | — | Observatory code or dictionary. |
| `times` | `str \| datetime \| Time \| list[str \| datetime \| Time]` | — | Observation time(s) [UTC]. |
| `bjd0` | `int \| float \| None` | `None` | Reference epoch of phase 0 [BJD<sub>TDB</sub>]; highest priority. One of `bjd0`, `hjd0` and `jd0` is required. |
| `hjd0` | `int \| float \| None` | `None` | Reference epoch of phase 0 [HJD, UTC]; used if `bjd0` is not given. |
| `jd0` | `int \| float \| None` | `None` | Reference epoch of phase 0 [JD, UTC]; used if neither `bjd0` nor `hjd0` is given. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `results_dict` | `dict[str, SkyCoord \| float \| Observer \| list]` | Dictionary with the keys below; the lists have one value per observation time. |
| `'coords'` | `SkyCoord` | Input coordinates converted to a `SkyCoord` object. |
| `'period'` | `float` | Period [d] (input value). |
| `'observatory'` | `Observer` | Observatory object (location and timezone). |
| `'bjd0'` | `float` | Reference epoch [BJD<sub>TDB</sub>]. |
| `'hjd0'` | `float` | Reference epoch [HJD, UTC]. |
| `'jd0'` | `float` | Reference epoch [JD, UTC]. |
| `'times'` | `list[str]` | Observation times (`YYYY-MM-DD HH:MM:SS` UTC). |
| `'times_bjd'` | `list[float]` | Observation times [BJD<sub>TDB</sub>]. |
| `'times_hjd'` | `list[float]` | Observation times [HJD, UTC]. |
| `'times_jd'` | `list[float]` | Observation times [JD, UTC]. |
| `'phases'` | `list[float]` | Phases, in [0, 1). |

**Raises:** `TypeError` for wrong types and `ValueError` for non-finite or out-of-range values, a missing reference epoch, or unparsable coordinates, observatories or times. A `PANORAMA_UserWarning` is issued if several reference epochs are given.

**Tutorial:** [`obs_tutorial.ipynb`](../Tutorials/obs_tutorial.ipynb), Sect. 6.2 — orbital phases of observations.

<br>

### `obs_phase_night`
```python
obs_phase_night(
                coords      : str | tuple[str | float, str | float] | list[str | float] | dict | SkyCoord,
                period      : int | float,
                observatory : str | dict,
                nights      : str | datetime | Time | list[str | datetime | Time],
                bjd0        : int | float | None = None,
                hjd0        : int | float | None = None,
                jd0         : int | float | None = None,
                min_alt     : int | float | u.Quantity = 30,
                show        : bool = True
    ) -> dict[str, SkyCoord | float | Observer | list | Figure]
```
Computes the range of phases covered on each night while the target is observable, i.e. between the astronomical twilights and above `min_alt`. The observable window is sampled on a 2-min grid, and the `min_alt` crossings are interpolated. The phases are computed in BJD<sub>TDB</sub> as in [`obs_phase`](#obs_phase). The figure shows the phases covered on each night, with the UTC start and end of each window, and the cumulative coverage of the run. Nights whose window is longer than the period are flagged as full coverage. The window runs from the first to the last crossing of `min_alt`, so a gap in which the target sinks below `min_alt` and rises again within the night (e.g. a circumpolar target in a long winter night) is counted as covered. Where the Sun never reaches −18°, a warning is issued and the night is reported as not observable. The function shows whether a campaign samples the whole orbit (e.g. for SB2 disentangling or light-curve coverage).

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `coords` | `str \| tuple[str \| float, str \| float] \| list[str \| float] \| dict \| SkyCoord` | — | Target coordinates. |
| `period` | `int \| float` | — | Period [d]; positive. |
| `observatory` | `str \| dict` | — | Observatory code or dictionary. |
| `nights` | `str \| datetime \| Time \| list[str \| datetime \| Time]` | — | Night(s), identified by their start date. |
| `bjd0` | `int \| float \| None` | `None` | Reference epoch of phase 0 [BJD<sub>TDB</sub>]; highest priority. One of `bjd0`, `hjd0` and `jd0` is required. |
| `hjd0` | `int \| float \| None` | `None` | Reference epoch of phase 0 [HJD, UTC]; used if `bjd0` is not given. |
| `jd0` | `int \| float \| None` | `None` | Reference epoch of phase 0 [JD, UTC]; used if neither `bjd0` nor `hjd0` is given. |
| `min_alt` | `int \| float \| u.Quantity` | `30` | Minimum altitude [deg, in [0, 90]]. |
| `show` | `bool` | `True` | Display the figure with `plt.show()`. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `results_dict` | `dict[str, SkyCoord \| float \| Observer \| list \| Figure]` | Dictionary with the keys below; the lists have one value per night. |
| `'coords'` | `SkyCoord` | Input coordinates converted to a `SkyCoord` object. |
| `'period'` | `float` | Period [d] (input value). |
| `'bjd0'` | `float` | Reference epoch [BJD<sub>TDB</sub>]. |
| `'hjd0'` | `float` | Reference epoch [HJD, UTC]. |
| `'jd0'` | `float` | Reference epoch [JD, UTC]. |
| `'observatory'` | `Observer` | Observatory object (location and timezone). |
| `'nights'` | `list[str]` | Nights of observation (`YYYY-MM-DD`). |
| `'phases'` | `list[list[float \| None]]` | Phases `[start, end]` covered on each night while the target is observable; wraps through 0 if start > end; `[None, None]` if not observable. |
| `'full_coverage'` | `list[bool]` | `True` if the observable window is longer than the period (every phase covered). |
| `'times'` | `list[list[str \| float]]` | UTC times `[start, end]` of the observable window (`YYYY-MM-DD HH:MM:SS`); `[NaN, NaN]` if not observable. |
| `'times_bjd'` | `list[list[float]]` | Times `[start, end]` of the observable window [BJD<sub>TDB</sub>]; `[NaN, NaN]` if not observable. |
| `'times_hjd'` | `list[list[float]]` | Times `[start, end]` of the observable window [HJD, UTC]; `[NaN, NaN]` if not observable. |
| `'times_jd'` | `list[list[float]]` | Times `[start, end]` of the observable window [JD, UTC]; `[NaN, NaN]` if not observable. |
| `'fig'` | `Figure` | The `matplotlib` phase-coverage figure. |

**Raises:** `TypeError` for wrong types and `ValueError` for non-finite or out-of-range values, a missing reference epoch, or unparsable coordinates, observatories or nights. A `PANORAMA_UserWarning` is issued if several reference epochs are given.

**Tutorial:** [`obs_tutorial.ipynb`](../Tutorials/obs_tutorial.ipynb), Sect. 6.3 — phase coverage of an observing run.

<br>

### `telescope_pointing`
```python
telescope_pointing(
                   coords      : str | tuple[str | float, str | float] | list[str | float] | dict | SkyCoord,
                   observatory : str | dict,
                   obstime     : str | datetime | Time | None = None,
                   show        : bool = True
    ) -> dict[str, SkyCoord | Time | Observer | float | str | Figure]
```
Computes the azimuth, elevation, cardinal direction, airmass, hour angle, local sidereal time and parallactic angle of a target, together with its separation from the Moon. The results are shown in a compass diagram and an elevation diagram. The hour angle uses the apparent right ascension of date (true equator and equinox, TETE frame), so that precession and nutation since J2000 are taken into account. With a slit spectrograph, the slit should be aligned with the parallactic angle at large airmass (≳ 1.3). This alignment avoids the wavelength-dependent slit losses caused by atmospheric differential refraction (Filippenko 1982).

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `coords` | `str \| tuple[str \| float, str \| float] \| list[str \| float] \| dict \| SkyCoord` | — | Target coordinates. |
| `observatory` | `str \| dict` | — | Observatory code or dictionary. |
| `obstime` | `str \| datetime \| Time \| None` | `None` | Observation time [UTC]; `None` = now. |
| `show` | `bool` | `True` | Display the figure with `plt.show()`. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `results_dict` | `dict[str, SkyCoord \| Time \| Observer \| float \| str \| Figure]` | Dictionary with the keys below. |
| `'coords'` | `SkyCoord` | Input coordinates converted to a `SkyCoord` object. |
| `'obstime'` | `Time` | Observation time. |
| `'observatory'` | `Observer` | Observatory object (location and timezone). |
| `'elevation'` | `float` | Elevation (altitude) above the horizon [deg]. |
| `'azimuth'` | `float` | Azimuth [deg, 0 = N, 90 = E]. |
| `'direction'` | `str` | Cardinal direction of the pointing (`'N'`, `'NE'`, ...). |
| `'airmass'` | `float` | Airmass sec z (`NaN` below the horizon). |
| `'hour_angle'` | `float` | Hour angle [h, in [−12, 12), negative = East of the meridian]. |
| `'lst'` | `str` | Local apparent sidereal time (`hh:mm:ss`). |
| `'parallactic_angle'` | `float` | Parallactic angle [deg]. |
| `'moon_sep'` | `float` | Angular separation from the Moon [deg]. |
| `'moon_illumination'` | `float` | Illuminated fraction of the Moon [%]. |
| `'fig'` | `Figure` | The `matplotlib` pointing figure (compass and elevation diagrams). |

**Raises:** `TypeError` for wrong types and `ValueError` for unparsable coordinates, observatories or times, or more than one time.

**Tutorial:** [`obs_tutorial.ipynb`](../Tutorials/obs_tutorial.ipynb), Sect. 7.1 — telescope pointing and parallactic angle.

<br>

### `binaralt`
```python
binaralt(
         block : bool = False
    ) -> None
```
Launches **BinarAlt**, a browser-based planning tool. BinarAlt provides target visibility, ephemerides, lunar information, live observatory weather, exposure scheduling, an interactive exposure timeline, and an observation-plan table and logbook. The interface (`binaralt.html`) is served on 127.0.0.1, on a free port chosen by the operating system. It opens in a new tab of the default web browser, not inline in the console or the notebook. It can be launched from a script, the Python console or a local Jupyter notebook. In contrast, it cannot be launched from a remote Jupyter server (JupyterHub, Colab, SSH) unless the port is forwarded. It requires a modern web browser with JavaScript enabled. The astronomical calculations run in the browser with Astronomy Engine, which is bundled in the page, so that they also work offline. The local server only relays the live weather requests to the observatory websites, because these websites do not allow direct requests from the page. Live weather is available for three observatories: the Observatorio del Teide (`"OT"`: SONG, STELLA and SPECULOOS stations), the Observatorio del Roque de los Muchachos (`"ORM"`: NOT, TNG, GTC, INT, MAGIC and Liverpool Telescope) and Calar Alto (`"CAHA"`: automatic weather station and RoboDIMM seeing monitor, read from the [Seeing and Extinction Monitor](https://www.caha.es/instruments/seeing-and-extinction-monitor) page). The other observatories have no weather panel. By default, sunset and sunrise follow the same definition as in `night_info`, with the dip of the horizon of the selected observatory. Exposures are scheduled in dark time, between the astronomical twilights. Every numeric reading is shown with its unit. The precipitation is always shown as `True` / `False`, whether the station gives a yes/no state or a rain amount, and `-` appears only when the station does not provide the value. Targets can be imported from and exported to CSV files with the columns `Name`, `RA`, `Dec`, `Period (d)`, `HJD0`, `JD0`, `Nº exposures`, `Exp. (s)`, `Own overhead (s)`, `Own min. alt. (°)` and `Priority (1-5)` (example: [`Tutorials/data_and_results/obs/data/northcircumpolar_targets.csv`](../Tutorials/data_and_results/obs/data/northcircumpolar_targets.csv)). A detailed user guide is available in [`BinarAlt_UserGuide.pdf`](BinarAlt_UserGuide.pdf). A copy of the guide is installed with the package next to the interface (`src/panorama/support/obs/`), and the question-mark icon in the corner of the interface opens this copy.

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `block` | `bool` | `False` | Keep the server in the foreground until `Ctrl+C` (needed in scripts), or run it in a background thread that stops when the Python session ends. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `None` | `None` | The interface is opened in the default web browser. |

**Raises:** `TypeError` if `block` is not a boolean and `FileNotFoundError` if `binaralt.html` is missing from the installation.

**Tutorial:** [`obs_tutorial.ipynb`](../Tutorials/obs_tutorial.ipynb), Sect. 7.2 — the BinarAlt planning interface.

---
<br>

## 4. Dependencies

| Package | Used for |
|---|---|
| `astroplan` | Observer, Sun and Moon events, twilights and target altitudes. |
| `astropy` | Coordinates, times, barycentric corrections and FITS headers. |
| `matplotlib` | Visibility, phase-coverage and pointing figures. |
| `numpy` | Numerical operations and grids. |
| `pandas` | FITS catalogs (`fits_catalog`). |

On the server side, `binaralt` uses only the Python standard library. Its live weather panel requires internet access. All the other functions work offline with the ephemerides and Earth-orientation tables bundled with `astropy`.

---
<br>

## 5. Internal Structure

| Path | Content |
|---|---|
| `src/panorama/obs.py` | Public functions, grouped in seven sections: `COORDINATES`, `TIME`, `SIGNAL-TO-NOISE`, `DATA`, `VISIBILITY`, `PERIODIC OBJECTS`, `OBSERVATIONS`. |
| `src/panorama/support/obs/obs_support.py` | Pre-defined observatories (`_OBSERVATORIES`) and instruments (`_INSTRUMENTS`). Coordinate parsing (`_coord`) and observer creation (`_get_observer`). Validation of the arguments shared by several functions (`_check_period`, `_check_epochs`, `_check_min_alt`, `_check_night`, `_check_time`, `_check_times`, `_check_per_observation`). Time conversions: the reference epoch into BJD<sub>TDB</sub>, HJD and JD, shared by `periodic_event`, `obs_phase` and `obs_phase_night` (`_reference_epochs`, with the BJD > HJD > JD priority of `_check_epochs`); observatory times into BJD<sub>TDB</sub> (`_bjd_tdb`, also used by `bary_corr`) and back into UTC (`_utc_from_bjd`, used by `periodic_event`). Night events: check of astroplan event times (`_is_event`); their formatting and durations (`_event_iso` and `_event_hours`, used by `night_info`; `_event_within`, used by `night_info` and `_event_minute`; `_event_minute` and `_format_hhmm`, used by `visibility`); the mean and true (apparent) solar midnight of a night, shared by `night_info`, `visibility`, `annual_visibility` and `obs_phase_night` (`_mean_midnight`, `_solar_midnight`); the altitude of the Sun at sunset and sunrise with the dip of the horizon at the elevation of the observatory, shared by `night_info` and `visibility` (`_sun_horizon`). Visibility: the interpolated observable intervals of a grid, shared by `visibility` and `annual_visibility` (`_above`, `_observable`). Periodic objects: phases of a periodic object at given times, shared by `obs_phase` and `obs_phase_night` (`_phases`), and drawing of phase ranges wrapped through phase 0 for `obs_phase_night` (`_draw_phase_range`). FITS files: observing night of an exposure (`_compute_obs_night`) and FITS header reading (`_get_header_value`). BinarAlt: the weather service (`_WeatherService`, queried with `_WeatherService._get`), with one fetcher per station (e.g. `_WeatherService._fetch_caha` for Calar Alto, which reads the data request of its page, `getSeeing.php`) and the normalization of every reading (`_WeatherService._with_units`: units on every numeric value and precipitation as `True` / `False`); the HTTP request handler (`_BinarAltRequestHandler`, whose `do_GET` and `log_message` keep the names imposed by `http.server`). |
| `src/panorama/support/obs/binaralt.html` | BinarAlt web interface. |
| `READMEs/BinarAlt_UserGuide.pdf` | BinarAlt user guide (documentation copy, linked from this README). |
| `src/panorama/support/units/units_support.py` | Validation of real numbers (`_check_real`), integers (`_check_integer`), boolean flags (`_check_bool`) and strings (`_check_string`), reused for exposure times, signal-to-noise ratios, periods, phases, numbers of nights and events, names, dates and the flags of the public functions. |
| `src/panorama/support/tex/tex_support.py` | Validation of output files (`_check_output_file`, used by `fits_catalog`). |
| `src/panorama/support/prismas/prismas_support.py` | Validation of directories (`_check_directory`, used by `fits_catalog` for `folder`). |
| `src/panorama/support/spec/spec_support.py` | Validation of NumPy arrays (`_check_array`, with any number of dimensions), reused by `_above` and `_observable`. |
| `src/panorama/support/package/package_style.py` | Terminal style shared by the whole package (see [Section 2.18 of the conventions](conventions_README.md#218-terminal-output)): category of the warnings of PANORAMA (`_PanoramaUserWarning`), displayed as `PANORAMA_UserWarning` and in color by the hooks that the package `__init__.py` installs, colors of the messages of `binaralt` (`_style`), and the stack level that makes the warnings of `_check_epochs` and `_compute_obs_night` point to the line of the user's code (`_caller_stacklevel`). |

---
<br>

## 6. Tutorial

The Jupyter notebook [`Tutorials/obs_tutorial.ipynb`](../Tutorials/obs_tutorial.ipynb) explains every function of the module through an observing campaign of OB stars from the ORM. It contains one section per group of functions and one subsection per function, except for `estimate_exposure` and `estimate_SNR`, which share a subsection. Each subsection gives the **physical background**, the **usage** of the function, a worked **example** and the **interpretation** of the results. The physical background covers coordinate systems, barycentric corrections and time scales, the CCD equation, twilights and sidereal time, ephemerides and phases, and differential refraction. The sections cover the following topics:

* **Coordinates:** notations, Galactic coordinates and runaway stars; angular separations and companions inside the fiber aperture.
* **Time:** barycentric correction along a year (figure), JD, HJD and BJD<sub>TDB</sub>, and the correction of measured radial velocities.
* **Signal-to-noise:** the CCD equation compared with the √t scaling (figure), exposure times and co-added spectra.
* **Data:** an observing log of *mock* HERMES FITS files (headers only, in `Tutorials/data_and_results/obs/data/observation_fits/`), with observing nights, airmasses and barycentric corrections.
* **Visibility:** the ephemerides of a night at the ORM, the visibility of three OB stars over that night and the visibility of ρ Leo over a year.
* **Periodic objects:** eclipses, phases computed in BJD<sub>TDB</sub> from the same epoch given as BJD, HJD and JD, and the phase coverage of a six-night run of a short-period eclipsing binary.
* **Observations:** a telescope pointing with its parallactic angle, and BinarAlt, which opens a browser tab and is launched only if `RUN_BINARALT = True` in the setup cell. The file `Tutorials/data_and_results/obs/data/northcircumpolar_targets.csv` is an example target list for its *Import CSV* button.

Figures are shown inline, and the CSV catalog is written to `Tutorials/data_and_results/obs/results/`. No internet access is needed, because only the live weather panel of BinarAlt uses it.

```bash
pip install -e ".[tutorials]"         # PANORAMA + JupyterLab and PyQt6 (tutorial extras)
cd Tutorials
jupyter lab obs_tutorial.ipynb        # Or: jupyter notebook obs_tutorial.ipynb
```

---
<br>

## 7. References

* Astropy Collaboration, Price-Whelan, A. M., Lim, P. L. et al. 2022, *ApJ*, 935, 167 — `astropy` (coordinates, times, barycentric corrections, FITS).
* Blaauw, A. 1961, *BAN*, 15, 265 — runaway OB stars.
* Cross, D. — *Astronomy Engine* (astronomical calculations of BinarAlt), [github.com/cosinekitty/astronomy](https://github.com/cosinekitty/astronomy).
* Eastman, J., Siverd, R. & Gaudi, B. S. 2010, *PASP*, 122, 935 — BJD<sub>TDB</sub> as the standard time stamp.
* Filippenko, A. V. 1982, *PASP*, 94, 715 — atmospheric differential refraction and the parallactic angle.
* Howell, S. B. 2006, *Handbook of CCD Astronomy*, 2nd edn. (Cambridge University Press) — the CCD equation (tutorial, Sect. 3.1).
* Hunter, J. D. 2007, *CSE*, 9, 90 — `matplotlib`.
* Meeus, J. 1998, *Astronomical Algorithms*, 2nd edn. (Willmann-Bell) — parallactic angle (tutorial, Sect. 7.1).
* Morris, B. M., Tollerud, E., Sipőcz, B. et al. 2018, *AJ*, 155, 128 — `astroplan`.
* Raskin, G., van Winckel, H., Hensberge, H. et al. 2011, *A&A*, 526, A69 — the HERMES spectrograph.
* Wright, J. T. & Eastman, J. D. 2014, *PASP*, 126, 838 — barycentric corrections at the cm/s level.
