# `panorama.units` — Physical Conversions and Derived Stellar Parameters

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT + citation](https://img.shields.io/badge/License-MIT%20%2B%20citation-yellow.svg)](../LICENSE)

> Doppler shifts, vacuum/air wavelengths, resolution limits, characteristic stellar velocities and derived stellar parameters (luminosities, radii, masses, centrifugal and radiative corrections of log g, and Eddington/ΩΓ limits).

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

`units` gathers the elementary physical conversions that recur throughout the spectroscopic analysis of (massive) stars:

* **Wavelength:** wavelength shifts ↔ radial velocities (non-relativistic or relativistic Doppler formula) and vacuum ↔ air wavelengths (Edlén 1966).
* **Velocity:** resolving power ↔ velocity resolution limit, thermal and microturbulent Doppler velocities, and Newtonian, radiation-corrected and rotation-corrected escape velocities.
* **Stellar parameters:** Stefan-Boltzmann luminosities and radii, spectroscopic masses, the centrifugal and radiative corrections of an effective log g, the spectroscopic luminosity ℒ = T<sub>eff</sub><sup>4</sup>/g and bolometric magnitudes. The module also computes the Eddington factor, together with the radiative and centrifugal accelerations that define the Eddington and ΩΓ limits.

<br>

**Conventions shared by the module:**
* Wavelengths are in Å and velocities in km/s. Positive radial velocities correspond to a receding source (redshift).
* Radii, masses and luminosities are in solar units (R<sub>☉</sub>, M<sub>☉</sub>, L<sub>☉</sub>) and use the IAU 2015 nominal solar values provided by `astropy`.
* Surface gravities are given as log<sub>10</sub>(g / [cm s<sup>−2</sup>]), and accelerations are given in cm s<sup>−2</sup>.
* **Gravity notation:** names ending in `_eff` refer to the effective gravity, e.g. the gravity fitted with model atmospheres, which is reduced by rotation and/or radiation pressure. Names ending in `_newton` refer to the Newtonian gravity GM/R<sup>2</sup>. The names `g_cen` and `g_rad` denote the centrifugal and radiative accelerations, so that g<sub>newton</sub> = g<sub>eff</sub> + g<sub>cen</sub> + g<sub>rad</sub>. Each quantity has a logarithmic counterpart (`logg_eff`, `logg_newton`, `logg_cen`, `logg_rad`).
* **Newtonian log g:** the functions `loggradius2mass`, `spec_luminosity` and `eddington` take the Newtonian log g through the argument `logg_newton`. This gravity is not reduced by rotation or radiation. A fitted (effective) gravity must therefore first be corrected with `logg_correction`, whose output `'logg_newton'` is then passed to these functions.
* All functions take scalar inputs. Functions with a single result return a `float`. Functions with several results return a `dict` that contains the inputs and the results, given as floats and, for flags, as booleans.
* All functions validate their inputs before any computation. Non-numeric inputs, including `bool`, raise `TypeError`, and non-finite (`nan`, `inf`) or out-of-range values raise `ValueError`. Error messages name the physical quantity, the argument and its unit (e.g. `Rest wavelength 'wl0' must be positive.`).
* Warnings (`PANORAMA_UserWarning`, a subclass of `UserWarning`) flag results that are computed but may be inaccurate or undefined. These cases are non-relativistic Doppler shifts with |v| ≥ 1 % of c, Edlén conversions outside 2000–10000 Å, an undefined `'v_esc_eff'` in `vescape` (v sin i ≥ v<sub>esc,rad</sub>) and stars beyond the ΩΓ limit in `eddington`.

The treatment of rotation is first order and spherical. It applies a statistical v sin i correction to log g and evaluates the ΩΓ limit at the equator. The full non-spherical geometry with gravity darkening is left for the planned `rot` module.

---
<br>

## 2. Function Summary

### Wavelength (`WAVELENGTH`)

| Function | Description |
|---|---|
| [`wl2kmps`](#wl2kmps) | Wavelength shift → radial velocity (non-relativistic Doppler). |
| [`kmps2wl`](#kmps2wl) | Radial velocity → wavelength shift (non-relativistic Doppler). |
| [`wl2kmps_rel`](#wl2kmps_rel) | Wavelength shift → radial velocity (relativistic Doppler). |
| [`kmps2wl_rel`](#kmps2wl_rel) | Radial velocity → wavelength shift (relativistic Doppler). |
| [`vac2air`](#vac2air) | Vacuum → air wavelength (Edlén 1966). |
| [`air2vac`](#air2vac) | Air → vacuum wavelength (Edlén 1966, exact inverse of `vac2air`). |

<br>

### Velocity (`VELOCITY`)

| Function | Description |
|---|---|
| [`R2kmps`](#r2kmps) | Resolving power → velocity resolution limit. |
| [`kmps2R`](#kmps2r) | Velocity resolution limit → required resolving power. |
| [`vthermal`](#vthermal) | Thermal velocity of an ion and total Doppler velocity with microturbulence. |
| [`vescape`](#vescape) | Newtonian and effective (radiation/rotation-corrected) escape velocities. |

<br>

### Stellar parameters (`STELLAR PARAMETERS`)

| Function | Description |
|---|---|
| [`teffradius2logL`](#teffradius2logl) | T<sub>eff</sub> and radius → log(L/L<sub>☉</sub>) (Stefan-Boltzmann law). |
| [`logLteff2radius`](#loglteff2radius) | log(L/L<sub>☉</sub>) and T<sub>eff</sub> → radius (Stefan-Boltzmann law). |
| [`loggradius2mass`](#loggradius2mass) | Newtonian log g and radius → spectroscopic mass. |
| [`logg_correction`](#logg_correction) | Centrifugal and (optionally) radiative correction of an effective log g → Newtonian log g. |
| [`spec_luminosity`](#spec_luminosity) | Spectroscopic luminosity ℒ = T<sub>eff</sub><sup>4</sup>/g in solar units. |
| [`logL2Mbol`](#logl2mbol) | log(L/L<sub>☉</sub>) → absolute bolometric magnitude. |
| [`Mbol2logL`](#mbol2logl) | Absolute bolometric magnitude → log(L/L<sub>☉</sub>). |
| [`eddington`](#eddington) | Eddington factor, radiative and centrifugal accelerations, effective gravity and Eddington/ΩΓ limits. |

---
<br>

## 3. Function Reference

The arguments of each function are listed in an **Inputs** table, and its outputs in a **Returns** table. Each entry ends with a link to the section of the module tutorial that explains the physical background, usage and results of the function. For functions that return a dictionary, the first row of the **Returns** table is the dictionary itself, and the following rows are its keys.

### `wl2kmps`
```python
wl2kmps(
        dwl : int | float,
        wl0 : int | float
    ) -> float
```
Converts a wavelength shift Δλ into a radial velocity v with the first-order Doppler formula, v = (Δλ / λ<sub>0</sub>) c, where λ<sub>0</sub> is the rest wavelength. Positive shifts are redshifts and correspond to a receding source. Δλ and λ<sub>0</sub> must refer to the same medium, either both in air or both in vacuum. A warning is issued when |v| ≥ 1 % of c. In this regime, `wl2kmps_rel` should be used instead. Shifts with |Δλ| ≥ λ<sub>0</sub> imply |v| ≥ c and are rejected. This function is the inverse of `kmps2wl`.

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `dwl` | `int \| float` | — | Wavelength shift Δλ = λ<sub>obs</sub> − λ<sub>0</sub> [Å]; must satisfy −λ<sub>0</sub> < Δλ < λ<sub>0</sub>. |
| `wl0` | `int \| float` | — | Rest wavelength λ<sub>0</sub> [Å]; must be positive. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `dkmps` | `float` | Radial velocity [km/s]; positive for a receding source. |

**Raises:** `TypeError` if any input is not a real number (booleans excluded); `ValueError` if any input is not finite, `wl0` is not positive or `dwl` is outside (−`wl0`, `wl0`).

**Tutorial:** [`units_tutorial.ipynb`](../Tutorials/units_tutorial.ipynb), Sect. 1.1 — non-relativistic Doppler shift.

<br>

### `kmps2wl`
```python
kmps2wl(
        dkmps : int | float,
        wl0   : int | float
    ) -> float
```
Converts a radial velocity into a wavelength shift with the first-order Doppler formula, Δλ = (v / c) λ<sub>0</sub>. The same conversion expresses velocity widths, e.g. v sin i, the macroturbulent velocity or the instrumental full width at half maximum (FWHM), in wavelength units at a given line. A warning is issued when |v| ≥ 1 % of c. In this regime, `kmps2wl_rel` should be used instead. This function is the inverse of `wl2kmps`.

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `dkmps` | `int \| float` | — | Radial velocity [km/s]; must satisfy \|v\| < c. |
| `wl0` | `int \| float` | — | Rest wavelength λ<sub>0</sub> [Å]; must be positive. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `dwl` | `float` | Wavelength shift Δλ = λ<sub>obs</sub> − λ<sub>0</sub> [Å]. |

**Raises:** `TypeError` if any input is not a real number (booleans excluded); `ValueError` if any input is not finite, \|v\| ≥ c or `wl0` is not positive.

**Tutorial:** [`units_tutorial.ipynb`](../Tutorials/units_tutorial.ipynb), Sect. 1.1 — non-relativistic Doppler shift.

<br>

### `wl2kmps_rel`
```python
wl2kmps_rel(
            dwl : int | float,
            wl0 : int | float
    ) -> float
```
Converts a wavelength shift into a radial velocity with the special-relativistic Doppler formula for purely radial motion. With the redshift z = Δλ / λ<sub>0</sub>, the formula gives β = ((1 + z)<sup>2</sup> − 1) / ((1 + z)<sup>2</sup> + 1), and the velocity is v = β c. Any positive observed wavelength gives −1 < β < 1. This function is the exact inverse of `kmps2wl_rel` and reduces to `wl2kmps` for |v| ≪ c.

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `dwl` | `int \| float` | — | Wavelength shift Δλ = λ<sub>obs</sub> − λ<sub>0</sub> [Å]; λ<sub>0</sub> + Δλ must be positive. |
| `wl0` | `int \| float` | — | Rest wavelength λ<sub>0</sub> [Å]; must be positive. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `dkmps` | `float` | Radial velocity [km/s]; positive for a receding source. |

**Raises:** `TypeError` if any input is not a real number (booleans excluded); `ValueError` if any input is not finite, `wl0` is not positive, the observed wavelength is not positive, or |β| ≥ 1 in floating-point arithmetic.

**Tutorial:** [`units_tutorial.ipynb`](../Tutorials/units_tutorial.ipynb), Sect. 1.2 — relativistic Doppler shift.

<br>

### `kmps2wl_rel`
```python
kmps2wl_rel(
            dkmps : int | float,
            wl0   : int | float
    ) -> float
```
Converts a radial velocity into a wavelength shift with the special-relativistic Doppler formula. The redshift is z = √((1 + β) / (1 − β)) − 1, with β = v / c, and the shift is Δλ = z λ<sub>0</sub>. This function is the exact inverse of `wl2kmps_rel` and reduces to `kmps2wl` for |v| ≪ c.

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `dkmps` | `int \| float` | — | Radial velocity [km/s]; must satisfy \|v\| < c. |
| `wl0` | `int \| float` | — | Rest wavelength λ<sub>0</sub> [Å]; must be positive. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `dwl` | `float` | Wavelength shift Δλ = λ<sub>obs</sub> − λ<sub>0</sub> [Å]. |

**Raises:** `TypeError` if any input is not a real number (booleans excluded); `ValueError` if any input is not finite, \|v\| ≥ c or `wl0` is not positive.

**Tutorial:** [`units_tutorial.ipynb`](../Tutorials/units_tutorial.ipynb), Sect. 1.2 — relativistic Doppler shift.

<br>

### `vac2air`
```python
vac2air(
        wl_vac : int | float
    ) -> float
```
Converts a vacuum wavelength into its value in standard air (15 °C, 101325 Pa, dry, 0.03 % CO<sub>2</sub>), λ<sub>air</sub> = λ<sub>vac</sub> / n. The refractive index n follows from the Edlén (1966) formula evaluated at the vacuum wavenumber. The formula is accurate between 2000 and 10000 Å, and a warning is issued outside this range. In addition, the formula diverges near 1603 Å. This function is the inverse of `air2vac`.

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `wl_vac` | `int \| float` | — | Vacuum wavelength [Å]; must be positive. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `wl_air` | `float` | Wavelength in standard air [Å]. |

**Raises:** `TypeError` if any input is not a real number (booleans excluded); `ValueError` if `wl_vac` is not finite or not positive, or if it lies at a pole of the Edlén formula, where the refractive index is non-physical.

**Tutorial:** [`units_tutorial.ipynb`](../Tutorials/units_tutorial.ipynb), Sect. 1.3 — vacuum and air wavelengths.

<br>

### `air2vac`
```python
air2vac(
        wl_air : int | float
    ) -> float
```
Converts an air wavelength into its vacuum value, λ<sub>vac</sub> = λ<sub>air</sub> n(λ<sub>vac</sub>), with the Edlén (1966) refractive index. Since n depends on the unknown λ<sub>vac</sub>, the equation is solved by fixed-point iteration. Five iterations make `air2vac` the inverse of `vac2air` to floating-point precision in the range 2000–10000 Å. A warning is issued outside this range.

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `wl_air` | `int \| float` | — | Air wavelength [Å]; must be positive. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `wl_vac` | `float` | Wavelength in vacuum [Å]. |

**Raises:** `TypeError` if any input is not a real number (booleans excluded); `ValueError` if `wl_air` is not finite or not positive, or the iteration reaches a pole of the Edlén formula.

**Tutorial:** [`units_tutorial.ipynb`](../Tutorials/units_tutorial.ipynb), Sect. 1.3 — vacuum and air wavelengths.

<br>

### `R2kmps`
```python
R2kmps(
       R : int | float
    ) -> float
```
Converts a spectral resolving power R into a velocity resolution limit, 1.32 c / R. Here, c / R is the velocity FWHM of the instrumental profile. The empirical factor 1.32 converts this width into the smallest broadening that can be considered resolved, e.g. the lower limit of a measurable v sin i. For R = 46000, the limit is ≈ 8.6 km/s.

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `R` | `int \| float` | — | Resolving power λ/Δλ [dimensionless]; must be positive. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `limit_kmps` | `float` | Velocity resolution limit, 1.32 c / R [km/s]. |

**Raises:** `TypeError` if any input is not a real number (booleans excluded); `ValueError` if `R` is not finite or not positive.

**Tutorial:** [`units_tutorial.ipynb`](../Tutorials/units_tutorial.ipynb), Sect. 2.1 — resolving power and velocity resolution.

<br>

### `kmps2R`
```python
kmps2R(
       limit_kmps : int | float
    ) -> float
```
Computes the resolving power required to resolve a given velocity, R = 1.32 c / v. For example, R ≈ 39600 for v sin i = 10 km/s. This function is the inverse of `R2kmps` and uses the same empirical factor.

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `limit_kmps` | `int \| float` | — | Velocity resolution limit [km/s]; must be positive. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `R` | `float` | Required resolving power λ/Δλ [dimensionless]. |

**Raises:** `TypeError` if any input is not a real number (booleans excluded); `ValueError` if `limit_kmps` is not finite or not positive.

**Tutorial:** [`units_tutorial.ipynb`](../Tutorials/units_tutorial.ipynb), Sect. 2.1 — resolving power and velocity resolution.

<br>

### `vthermal`
```python
vthermal(
         teff        : int | float,
         atomic_mass : int | float,
         vmic        : int | float = 0.
    ) -> dict[str, float]
```
Computes the thermal velocity of an ion, defined as the most probable speed, v<sub>th</sub> = √(2 k<sub>B</sub> T / (A m<sub>u</sub>)). Here, T is the temperature, A the atomic mass, m<sub>u</sub> the atomic mass unit and k<sub>B</sub> the Boltzmann constant. The function also computes the total Doppler velocity, in which the microturbulent velocity ξ is added in quadrature, v<sub>D</sub> = √(v<sub>th</sub><sup>2</sup> + ξ<sup>2</sup>). The Doppler width is Δλ<sub>D</sub> = (v<sub>D</sub> / c) λ<sub>0</sub>, which follows from `kmps2wl`, and the Gaussian FWHM is 2 √(ln 2) Δλ<sub>D</sub>. Macroturbulence is excluded by design. Like rotation, it is applied as a convolution of the emergent flux profile, and its radial-tangential profile is not Gaussian. In OB stars, thermal broadening is relevant only for H and He lines. For example, v<sub>th</sub>(H, 30 kK) ≈ 22 km/s, compared with v<sub>th</sub>(Si, 30 kK) ≈ 4 km/s.

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `teff` | `int \| float` | — | Temperature [K], usually the effective temperature; must be positive. |
| `atomic_mass` | `int \| float` | — | Atomic mass of the absorbing species [u] (e.g. 1.008 H, 4.003 He, 28.086 Si); must be positive. |
| `vmic` | `int \| float` | `0.` | Microturbulent velocity ξ [km/s]; must be non-negative. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `results_dict` | `dict[str, float]` | Dictionary with the keys below. |
| `'teff'` | `float` | Temperature [K] (input value). |
| `'atomic_mass'` | `float` | Atomic mass [u] (input value). |
| `'vmic'` | `float` | Microturbulent velocity [km/s] (input value). |
| `'v_th'` | `float` | Thermal (most probable) velocity [km/s]. |
| `'v_doppler'` | `float` | Total Doppler velocity, thermal and microturbulent motions added in quadrature [km/s]. |

**Raises:** `TypeError` if any input is not a real number (booleans excluded); `ValueError` if any input is not finite, `teff` or `atomic_mass` is not positive, or `vmic` is negative.

**Tutorial:** [`units_tutorial.ipynb`](../Tutorials/units_tutorial.ipynb), Sect. 2.2 — thermal and microturbulent velocities.

<br>

### `vescape`
```python
vescape(
        mass   : int | float,
        radius : int | float,
        gamma  : int | float = 0.,
        vsini  : int | float = 0.
    ) -> dict[str, float]
```
Computes the Newtonian photospheric escape velocity, v<sub>esc</sub> = √(2 G M / R), where M and R are the stellar mass and radius, and its corrections for radiation and rotation. The radiation-corrected escape velocity accounts for the radiative acceleration on free electrons through the electron-scattering Eddington factor Γ<sub>e</sub>, v<sub>esc,rad</sub> = v<sub>esc</sub> √(1 − Γ<sub>e</sub>). The rotation-corrected escape velocity is v<sub>esc,cen</sub> = √(v<sub>esc</sub><sup>2</sup> − (v sin i)<sup>2</sup>). The combined correction is v<sub>esc,eff</sub> = √(v<sub>esc,rad</sub><sup>2</sup> − (v sin i)<sup>2</sup>). If v sin i ≥ v<sub>esc,rad</sub>, v<sub>esc,eff</sub> is undefined, and the function issues a warning and returns `NaN` for it, as `eddington` does for `'logg_eff'` beyond the ΩΓ limit. The rotational corrections use v sin i as a proxy for the equatorial rotational velocity. Therefore, they underestimate the true centrifugal correction. For line-driven winds, the ratio of the terminal wind velocity to the radiation-corrected escape velocity is v<sub>∞</sub> / v<sub>esc,rad</sub> ≈ 2.6 for T<sub>eff</sub> ≳ 21 kK, ≈ 1.3 for 10 kK ≲ T<sub>eff</sub> ≲ 21 kK (bi-stability jump) and ≈ 0.7 below 10 kK (Lamers et al. 1995).

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `mass` | `int \| float` | — | Stellar mass [M<sub>☉</sub>]; must be positive. |
| `radius` | `int \| float` | — | Stellar radius [R<sub>☉</sub>]; must be positive. |
| `gamma` | `int \| float` | `0.` | Electron-scattering Eddington factor Γ<sub>e</sub> [dimensionless], in [0, 1) (see `eddington`). |
| `vsini` | `int \| float` | `0.` | Projected rotational velocity v sin i [km/s]; must be non-negative. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `results_dict` | `dict[str, float]` | Dictionary with the keys below. |
| `'mass'` | `float` | Stellar mass [M<sub>☉</sub>] (input value). |
| `'radius'` | `float` | Stellar radius [R<sub>☉</sub>] (input value). |
| `'gamma'` | `float` | Eddington factor Γ<sub>e</sub> [dimensionless] (input value). |
| `'vsini'` | `float` | Projected rotational velocity [km/s] (input value). |
| `'v_esc'` | `float` | Newtonian escape velocity [km/s]. |
| `'v_esc_rad'` | `float` | Escape velocity corrected for the radiative acceleration on free electrons [km/s]. |
| `'v_esc_cen'` | `float` | Escape velocity corrected for the projected centrifugal contribution [km/s]. |
| `'v_esc_eff'` | `float` | Escape velocity corrected for both the radiative and the projected centrifugal contributions [km/s] (`NaN`, with a warning, if `vsini` ≥ v<sub>esc,rad</sub>). |

**Raises:** `TypeError` if any input is not a real number (booleans excluded); `ValueError` if any input is not finite, `mass` or `radius` is not positive, `vsini` is negative, `gamma` is outside [0, 1), or `vsini` is not smaller than v<sub>esc</sub>.

**Tutorial:** [`units_tutorial.ipynb`](../Tutorials/units_tutorial.ipynb), Sect. 2.3 — photospheric escape velocity.

<br>

### `teffradius2logL`
```python
teffradius2logL(
                teff   : int | float,
                radius : int | float
    ) -> float
```
Computes the bolometric luminosity from the Stefan-Boltzmann law, L = 4π R<sup>2</sup> σ T<sub>eff</sub><sup>4</sup>, where σ is the Stefan-Boltzmann constant. The luminosity is expressed in units of the IAU 2015 nominal L<sub>☉</sub> = 3.828 × 10<sup>26</sup> W, which, together with the nominal R<sub>☉</sub>, implies T<sub>eff,☉</sub> ≈ 5772 K. This function is the inverse of `logLteff2radius`.

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `teff` | `int \| float` | — | Effective temperature [K]; must be positive. |
| `radius` | `int \| float` | — | Stellar radius [R<sub>☉</sub>]; must be positive. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `logL` | `float` | Bolometric luminosity, log(L/L<sub>☉</sub>). |

**Raises:** `TypeError` if any input is not a real number (booleans excluded); `ValueError` if any input is not finite or not positive.

**Tutorial:** [`units_tutorial.ipynb`](../Tutorials/units_tutorial.ipynb), Sect. 3.1 — Stefan-Boltzmann law.

<br>

### `logLteff2radius`
```python
logLteff2radius(
                logL : int | float,
                teff : int | float
    ) -> float
```
Computes the stellar radius from the Stefan-Boltzmann law, R = √(L / (4π σ T<sub>eff</sub><sup>4</sup>)). A typical application combines a spectroscopic T<sub>eff</sub> with a photometric luminosity derived from a Gaia distance and a bolometric correction. This function is the inverse of `teffradius2logL`.

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `logL` | `int \| float` | — | Bolometric luminosity, log(L/L<sub>☉</sub>). |
| `teff` | `int \| float` | — | Effective temperature [K]; must be positive. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `radius` | `float` | Stellar radius [R<sub>☉</sub>]. |

**Raises:** `TypeError` if any input is not a real number (booleans excluded); `ValueError` if any input is not finite or `teff` is not positive.

**Tutorial:** [`units_tutorial.ipynb`](../Tutorials/units_tutorial.ipynb), Sect. 3.1 — Stefan-Boltzmann law.

<br>

### `loggradius2mass`
```python
loggradius2mass(
                logg_newton : int | float,
                radius      : int | float
    ) -> float
```
Computes the spectroscopic mass, M = g<sub>newton</sub> R<sup>2</sup> / G. The argument `logg_newton` must be the Newtonian gravity. In rotating stars, the fitted gravity is reduced by the centrifugal acceleration, and it is also reduced by radiation pressure if the model atmosphere does not include it. Such a reduced gravity underestimates the mass and must first be corrected with `logg_correction`. Spectroscopic masses of OB stars are often systematically lower than evolutionary masses. This effect is known as the mass discrepancy (Herrero et al. 1992).

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `logg_newton` | `int \| float` | — | Newtonian surface gravity GM/R<sup>2</sup>, log<sub>10</sub>(g / [cm s<sup>−2</sup>]); a fitted gravity must be corrected first with `logg_correction` (its `'logg_newton'`). |
| `radius` | `int \| float` | — | Stellar radius [R<sub>☉</sub>]; must be positive. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `mass` | `float` | Spectroscopic mass [M<sub>☉</sub>]. |

**Raises:** `TypeError` if any input is not a real number (booleans excluded); `ValueError` if any input is not finite, 10<sup>log g<sub>newton</sub></sup> overflows or `radius` is not positive.

**Tutorial:** [`units_tutorial.ipynb`](../Tutorials/units_tutorial.ipynb), Sect. 3.3 — spectroscopic mass.

<br>

### `logg_correction`
```python
logg_correction(
                logg_eff  : int | float,
                teff      : int | float,
                vsini     : int | float,
                radius    : int | float,
                H_frac    : int | float = 0.7,
                radiative : bool = False
    ) -> dict[str, float | bool]
```
Corrects an effective (fitted) gravity for the centrifugal and, optionally, the radiative accelerations to obtain the Newtonian gravity, g<sub>newton</sub> = g<sub>eff</sub> + g<sub>rad</sub> + g<sub>cen</sub>. The accelerations add linearly, so the individual corrections in dex are not additive. The two terms must therefore be compared through `'g_rad'` and `'g_cen'`. Each term can be applied separately. The default `radiative=False` gives only the centrifugal correction, whereas `vsini=0` with `radiative=True` gives only the radiative correction.

* **Centrifugal term:** the first-order statistical correction is g<sub>cen</sub> = (v sin i)<sup>2</sup> / R (Herrero et al. 1992; Repolust et al. 2004). Since v sin i ≤ v<sub>eq</sub>, where v<sub>eq</sub> is the equatorial rotational velocity, g<sub>cen</sub> is a lower limit to the equatorial centrifugal acceleration. The correction is ~0.01 dex for slow rotators, but it can reach ~0.1 dex for v sin i ≳ 250 km/s in giants and supergiants.
* **Radiative term:** the radiative acceleration on free electrons is g<sub>rad</sub> = κ<sub>e</sub> σ T<sub>eff</sub><sup>4</sup> / c, with κ<sub>e</sub> = σ<sub>T</sub> (1 + X) / (2 m<sub>u</sub>) ≈ 0.2003 (1 + X) cm<sup>2</sup> g<sup>−1</sup>, where X is the hydrogen mass fraction. The function `eddington` uses the same expression. The acceleration depends only on T<sub>eff</sub> and X, and it is a lower limit to the total radiative acceleration. **This term must be applied only when `logg_eff` does not already include radiation pressure.** Model atmospheres that include radiation pressure in the hydrostatic equilibrium, e.g. FASTWIND, CMFGEN, TLUSTY or ATLAS, already return a gravity that is Newtonian with respect to radiation. For this reason, the default is `radiative=False`, and `radiative=True` must be set explicitly only for effective gravities. The term is large for hot, luminous stars: g<sub>rad</sub> ≈ 520 cm s<sup>−2</sup> at 30 kK, which corresponds to ≈ +0.18 dex at log g = 3.0.

The output `'logg_newton'` is the input of `loggradius2mass`, `spec_luminosity` and `eddington`. If `eddington` is called with the same `vsini`, it returns g<sub>eff</sub> = 10<sup>log g<sub>eff</sub></sup> when `radiative=True`, or 10<sup>log g<sub>eff</sub></sup> − g<sub>rad</sub> when `radiative=False`.

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `logg_eff` | `int \| float` | — | Effective (fitted) surface gravity, log<sub>10</sub>(g / [cm s<sup>−2</sup>]). |
| `teff` | `int \| float` | — | Effective temperature [K]; must be positive (used only for the radiative term). |
| `vsini` | `int \| float` | — | Projected rotational velocity [km/s]; must be non-negative (0, with `radiative=True`, for the radiative correction only). |
| `radius` | `int \| float` | — | Stellar radius [R<sub>☉</sub>]; must be positive. |
| `H_frac` | `int \| float` | `0.7` | Hydrogen mass fraction X [dimensionless], in [0, 1] (used only for the radiative term). |
| `radiative` | `bool` | `False` | If `False`, only the centrifugal correction is applied, as required for FASTWIND, CMFGEN, TLUSTY or ATLAS gravities; if `True`, the radiative term is also applied (effective gravities only). |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `results_dict` | `dict[str, float \| bool]` | Dictionary with the keys below. |
| `'logg_eff'` | `float` | Effective surface gravity, log<sub>10</sub>(g / [cm s<sup>−2</sup>]) (input value). |
| `'teff'` | `float` | Effective temperature [K] (input value). |
| `'vsini'` | `float` | Projected rotational velocity [km/s] (input value). |
| `'radius'` | `float` | Stellar radius [R<sub>☉</sub>] (input value). |
| `'H_frac'` | `float` | Hydrogen mass fraction X [dimensionless] (input value). |
| `'radiative'` | `bool` | `True` if the radiative term is applied (input value). |
| `'g_eff'` | `float` | Effective surface gravity, 10<sup>log g<sub>eff</sub></sup> [cm s<sup>−2</sup>]. |
| `'g_rad'` | `float` | Applied radiative acceleration on free electrons, κ<sub>e</sub> σ T<sub>eff</sub><sup>4</sup> / c [cm s<sup>−2</sup>] (0 if `radiative=False`). |
| `'logg_rad'` | `float` | log<sub>10</sub>(g<sub>rad</sub> / [cm s<sup>−2</sup>]) (−inf if `radiative=False`). |
| `'g_cen'` | `float` | Centrifugal acceleration, (v sin i)<sup>2</sup> / R [cm s<sup>−2</sup>] (0 if v sin i = 0). |
| `'logg_cen'` | `float` | log<sub>10</sub>(g<sub>cen</sub> / [cm s<sup>−2</sup>]) (−inf if v sin i = 0). |
| `'g_newton'` | `float` | Newtonian gravity, g<sub>eff</sub> + g<sub>rad</sub> + g<sub>cen</sub> [cm s<sup>−2</sup>]. |
| `'logg_newton'` | `float` | Corrected (Newtonian) surface gravity, log<sub>10</sub>(g<sub>newton</sub> / [cm s<sup>−2</sup>]). |
| `'dlogg'` | `float` | Total correction applied, log g<sub>newton</sub> − log g<sub>eff</sub> [dex, non-negative]. |

**Raises:** `TypeError` if any input is not a real number (booleans excluded) or `radiative` is not a boolean; `ValueError` if any input is not finite, `teff` or `radius` is not positive, `vsini` is negative, `H_frac` is outside [0, 1], or the computed accelerations are not finite.

**Tutorial:** [`units_tutorial.ipynb`](../Tutorials/units_tutorial.ipynb), Sects. 3.4 — centrifugal correction of log g, 3.5 — radiative correction of log g, and 3.6 — combined correction of log g.

<br>

### `spec_luminosity`
```python
spec_luminosity(
                teff        : int | float,
                logg_newton : int | float
    ) -> float
```
Computes the spectroscopic luminosity ℒ = T<sub>eff</sub><sup>4</sup> / g<sub>newton</sub> ∝ L / M (Langer & Kudritzki 2014) in solar units. The result is log(ℒ/ℒ<sub>☉</sub>) = 4 log T<sub>eff</sub> − log g<sub>newton</sub> − log ℒ<sub>☉</sub>, where log ℒ<sub>☉</sub> ≈ 10.61 is derived from the IAU 2015 nominal solar values. ℒ is independent of the distance and proportional to the electron-scattering Eddington factor. It defines the vertical axis of the spectroscopic Hertzsprung-Russell diagram (sHRD).

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `teff` | `int \| float` | — | Effective temperature [K]; must be positive. |
| `logg_newton` | `int \| float` | — | Newtonian surface gravity GM/R<sup>2</sup>, log<sub>10</sub>(g / [cm s<sup>−2</sup>]); a fitted gravity must be corrected first with `logg_correction` (its `'logg_newton'`). |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `logLspec` | `float` | Spectroscopic luminosity, log(ℒ/ℒ<sub>☉</sub>). |

**Raises:** `TypeError` if any input is not a real number (booleans excluded); `ValueError` if any input is not finite or `teff` is not positive.

**Tutorial:** [`units_tutorial.ipynb`](../Tutorials/units_tutorial.ipynb), Sect. 3.7 — spectroscopic luminosity.

<br>

### `logL2Mbol`
```python
logL2Mbol(
          logL : int | float
    ) -> float
```
Computes the absolute bolometric magnitude, M<sub>bol</sub> = 4.74 − 2.5 log(L/L<sub>☉</sub>), with the IAU 2015 Resolution B2 zero point (M<sub>bol,☉</sub> = 4.74 mag). The absolute bolometric magnitude is related to the absolute visual magnitude M<sub>V</sub> through the bolometric correction, M<sub>bol</sub> = M<sub>V</sub> + BC<sub>V</sub>. This function is the inverse of `Mbol2logL`.

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `logL` | `int \| float` | — | Bolometric luminosity, log(L/L<sub>☉</sub>). |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `Mbol` | `float` | Absolute bolometric magnitude [mag]. |

**Raises:** `TypeError` if any input is not a real number (booleans excluded); `ValueError` if `logL` is not finite.

**Tutorial:** [`units_tutorial.ipynb`](../Tutorials/units_tutorial.ipynb), Sect. 3.2 — bolometric magnitudes.

<br>

### `Mbol2logL`
```python
Mbol2logL(
          Mbol : int | float
    ) -> float
```
Computes the bolometric luminosity, log(L/L<sub>☉</sub>) = (4.74 − M<sub>bol</sub>) / 2.5, with the IAU 2015 Resolution B2 zero point. This function is the inverse of `logL2Mbol`.

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `Mbol` | `int \| float` | — | Absolute bolometric magnitude [mag]. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `logL` | `float` | Bolometric luminosity, log(L/L<sub>☉</sub>). |

**Raises:** `TypeError` if any input is not a real number (booleans excluded); `ValueError` if `Mbol` is not finite.

**Tutorial:** [`units_tutorial.ipynb`](../Tutorials/units_tutorial.ipynb), Sect. 3.2 — bolometric magnitudes.

<br>

### `eddington`
```python
eddington(
          teff        : int | float,
          logg_newton : int | float,
          radius      : int | float,
          mass        : int | float | None = None,
          H_frac      : int | float = 0.7,
          vsini       : int | float = 0.
    ) -> dict[str, float | bool]
```
Computes the Eddington luminosity L<sub>edd</sub> = 4π G M c / κ<sub>e</sub>, the bolometric luminosity L<sub>bol</sub> and the electron-scattering Eddington factor Γ<sub>e</sub> = L<sub>bol</sub> / L<sub>edd</sub>. It also computes the radiative acceleration g<sub>rad</sub> = κ<sub>e</sub> σ T<sub>eff</sub><sup>4</sup> / c and the centrifugal acceleration g<sub>cen</sub> = (v sin i)<sup>2</sup> / R, both with the same expressions as `logg_correction`, and the effective gravity g<sub>eff</sub> = g<sub>newton</sub> − g<sub>rad</sub> − g<sub>cen</sub>. The opacity is that of electron scattering in a fully ionized H/He plasma, κ<sub>e</sub> = σ<sub>T</sub> (1 + X) / (2 m<sub>u</sub>) ≈ 0.2003 (1 + X) cm<sup>2</sup> g<sup>−1</sup>. Γ<sub>e</sub> is therefore a lower limit to the true Eddington factor. If no mass is given, the spectroscopic mass M = g<sub>newton</sub> R<sup>2</sup> / G is used. In that case, g<sub>eff</sub> ≤ 0 is equivalent to the ΩΓ limit, Γ<sub>e</sub> + (v sin i / v<sub>kep</sub>)<sup>2</sup> ≥ 1, where v<sub>kep</sub> is the Keplerian velocity (Langer 1997, 1998). A warning is issued beyond the ΩΓ limit, where `'logg_eff'` is NaN.

The argument `logg_newton` must be the **Newtonian** gravity. A fitted gravity is already reduced by the centrifugal acceleration. If the model atmosphere does not include radiation pressure, it is also reduced by g<sub>rad</sub>. The fitted gravity must therefore first be corrected with `logg_correction`, with `radiative=False` for FASTWIND, CMFGEN, TLUSTY or ATLAS gravities. Its output `'logg_newton'` is then passed to `eddington`. Otherwise, g<sub>cen</sub> (or g<sub>rad</sub>) is subtracted twice. With this workflow, `'g_eff'` recovers the fitted gravity, minus g<sub>rad</sub> if `radiative=False`. The treatment is spherical. The argument `radius` is taken as the equatorial radius, and the radiative flux is assumed to be uniform. Since v sin i ≤ v<sub>eq</sub>, g<sub>cen</sub> is a lower limit to the equatorial centrifugal acceleration.

**Inputs:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `teff` | `int \| float` | — | Effective temperature [K]; must be positive. |
| `logg_newton` | `int \| float` | — | Newtonian surface gravity GM/R<sup>2</sup>, log<sub>10</sub>(g / [cm s<sup>−2</sup>]); a fitted gravity must be corrected first with `logg_correction` (its `'logg_newton'`). |
| `radius` | `int \| float` | — | Stellar radius [R<sub>☉</sub>]; must be positive. |
| `mass` | `int \| float \| None` | `None` | Stellar mass [M<sub>☉</sub>]; if `None`, the spectroscopic mass M = g R<sup>2</sup> / G is used. |
| `H_frac` | `int \| float` | `0.7` | Hydrogen mass fraction X [dimensionless], in [0, 1]. |
| `vsini` | `int \| float` | `0.` | Projected rotational velocity [km/s]; must be non-negative. |

**Returns:**

| Return | Type | Description |
|---|---|---|
| `results_dict` | `dict[str, float \| bool]` | Dictionary with the keys below. |
| `'teff'` | `float` | Effective temperature [K] (input value). |
| `'logg_newton'` | `float` | Newtonian surface gravity, log<sub>10</sub>(g / [cm s<sup>−2</sup>]) (input value). |
| `'radius'` | `float` | Stellar radius [R<sub>☉</sub>] (input value). |
| `'mass'` | `float` | Stellar mass [M<sub>☉</sub>] (input value, or the spectroscopic mass if `None` is given). |
| `'H_frac'` | `float` | Hydrogen mass fraction X [dimensionless] (input value). |
| `'vsini'` | `float` | Projected rotational velocity [km/s] (input value). |
| `'L_edd'` | `float` | Eddington luminosity [L<sub>☉</sub>]. |
| `'L_bol'` | `float` | Bolometric luminosity [L<sub>☉</sub>]. |
| `'gamma_e'` | `float` | Electron-scattering Eddington factor Γ<sub>e</sub> = L<sub>bol</sub> / L<sub>edd</sub> [dimensionless]. |
| `'g_newton'` | `float` | Newtonian gravity, 10<sup>log g<sub>newton</sub></sup> [cm s<sup>−2</sup>]. |
| `'g_cen'` | `float` | Centrifugal acceleration, (v sin i)<sup>2</sup> / R [cm s<sup>−2</sup>] (0 if v sin i = 0). |
| `'logg_cen'` | `float` | log<sub>10</sub>(g<sub>cen</sub> / [cm s<sup>−2</sup>]) (−inf if v sin i = 0). |
| `'g_rad'` | `float` | Radiative acceleration on free electrons [cm s<sup>−2</sup>]. |
| `'logg_rad'` | `float` | log<sub>10</sub>(g<sub>rad</sub> / [cm s<sup>−2</sup>]). |
| `'g_eff'` | `float` | Effective gravity, g<sub>newton</sub> − g<sub>rad</sub> − g<sub>cen</sub> [cm s<sup>−2</sup>] (negative beyond the ΩΓ limit). |
| `'logg_eff'` | `float` | log<sub>10</sub>(g<sub>eff</sub> / [cm s<sup>−2</sup>]) (NaN if g<sub>eff</sub> ≤ 0). |
| `'eddington_limit'` | `bool` | `True` if Γ<sub>e</sub> ≥ 1, `False` otherwise. |
| `'omega_gamma_limit'` | `bool` | `True` if g<sub>eff</sub> ≤ 0 (ΩΓ limit reached), `False` otherwise. |

**Raises:** `TypeError` if any input is not a real number (booleans excluded); `ValueError` if any input is not finite, 10<sup>log g<sub>newton</sub></sup> overflows, `teff`, `radius` or `mass` is not positive, `H_frac` is outside [0, 1] or `vsini` is negative.

**Tutorial:** [`units_tutorial.ipynb`](../Tutorials/units_tutorial.ipynb), Sect. 3.8 — Eddington factor and the ΩΓ limit.

---
<br>

## 4. Dependencies

| Package | Used for |
|---|---|
| `astropy` | Physical constants (IAU 2015 nominal solar values) and unit conversions. |
| `numpy` | Numerical operations and finiteness checks. |

---
<br>

## 5. Internal Structure

| Path | Content |
|---|---|
| `src/panorama/units.py` | Public functions, grouped in three sections: `WAVELENGTH`, `VELOCITY`, `STELLAR PARAMETERS`. |
| `src/panorama/support/units/units_support.py` | `VALIDATION`: validation of real-valued, integer and boolean inputs (`_check_real`, `_check_integer` and `_check_bool`: type, finiteness and range, with the physical quantity and unit in the error message), shared by every function of the module and reused by `panorama.obs` (exposure times, signal-to-noise ratios, periods and phases), `panorama.spec` (wavelength limits and sample regions) and `panorama.prismas`. Validation of strings (`_check_string`: type and non-emptiness) and of objects of a given class, e.g. dictionaries and matplotlib figures (`_check_instance`), reused by every other module. `ACCELERATIONS`: `_logg2g` (log g → g in cm s<sup>−2</sup>, with an overflow check; used by `loggradius2mass`, `logg_correction` and `eddington`), `_electron_opacity` (κ<sub>e</sub> = σ<sub>T</sub> (1 + X) / (2 m<sub>u</sub>) ≈ 0.2003 (1 + X) cm<sup>2</sup> g<sup>−1</sup>), `_radiative_acceleration` (g<sub>rad</sub> = κ<sub>e</sub> σ T<sub>eff</sub><sup>4</sup> / c) and `_centrifugal_acceleration` (g<sub>cen</sub> = (v sin i)<sup>2</sup> / R), shared by `logg_correction` and `eddington` so that both always use the same expressions. `REFRACTION`: `_edlen_refractive_index` (Edlén 1966 refractive index of standard air), shared by `vac2air` and `air2vac`. |
| `src/panorama/support/package/package_style.py` | Terminal style shared by the whole package (see [Section 2.18 of the conventions](conventions_README.md#218-terminal-output)): category of the warnings of PANORAMA (`_PanoramaUserWarning`), displayed as `PANORAMA_UserWarning` and in color by the hooks that the package `__init__.py` installs. |

---
<br>

## 6. Tutorial

The Jupyter notebook [`Tutorials/units_tutorial.ipynb`](../Tutorials/units_tutorial.ipynb) explains every function of the module. It contains one section per group of functions (*Wavelength*, *Velocity*, *Stellar parameters*) and one subsection per function. Inverse pairs share a subsection, whereas the centrifugal, radiative and combined corrections of `logg_correction` have one subsection each. Each subsection presents the **physical background**, i.e. the equations, assumptions and limits of validity, and the **usage** of the function. It then gives a worked **example** with realistic values for OB stars and the **interpretation** of the results. The notebook covers the following topics:

* **Wavelength:** first-order and relativistic Doppler shifts, with a figure of the error of the first-order formula and the blue edge of a UV wind line, and vacuum and air wavelengths with the Edlén (1966) formula and the equivalent velocity offset across the optical range.
* **Velocity:** resolving power and velocity resolution of spectrographs, thermal and microturbulent Doppler velocities, with a figure of v<sub>th</sub> as a function of temperature, and escape velocities and wind terminal velocities.
* **Stellar parameters:** the Stefan-Boltzmann law, with lines of constant radius in the Hertzsprung-Russell diagram (HRD), bolometric magnitudes, spectroscopic masses and their uncertainties, the spectroscopic luminosity and the Eddington limit, and the Eddington factor, effective gravity and critical rotation (ΩΓ limit) of a rotating star. Three separate subsections explain the centrifugal, radiative and combined corrections of log g with `logg_correction`. They include figures of the centrifugal correction as a function of v sin i and of g<sub>rad</sub> as a function of T<sub>eff</sub>.

The notebook requires no input data or internet access and writes no files. It ends with the list of references cited in the text.

```bash
pip install -e ".[tutorials]"         # PANORAMA + JupyterLab and PyQt6 (tutorial extras)
cd Tutorials
jupyter lab units_tutorial.ipynb      # Or: jupyter notebook units_tutorial.ipynb
```

---
<br>

## 7. References

* Astropy Collaboration, Price-Whelan, A. M., Lim, P. L. et al. 2022, *ApJ*, 935, 167 — `astropy` (physical constants and units).
* Castor, J. I., Abbott, D. C. & Klein, R. I. 1975, *ApJ*, 195, 157 — theory of line-driven winds (tutorial, Sect. 2.3).
* Edlén, B. 1966, *Metrologia*, 2, 71 — refractive index of standard air (`vac2air`, `air2vac`).
* Gray, D. F. 2005, *The Observation and Analysis of Stellar Photospheres*, 3rd edn. (Cambridge University Press) — line broadening, micro- and macroturbulence (tutorial, Sect. 2.2).
* Herrero, A., Kudritzki, R. P., Vílchez, J. M. et al. 1992, *A&A*, 261, 209 — centrifugal correction of log g (`logg_correction`); mass discrepancy (`loggradius2mass`).
* Lamers, H. J. G. L. M., Snow, T. P. & Lindholm, D. M. 1995, *ApJ*, 455, 269 — v<sub>∞</sub> / v<sub>esc</sub> ratio and bi-stability jump (`vescape`).
* Langer, N. 1997, *ASP Conf. Ser.*, 120, 83 — the ΩΓ limit (`eddington`).
* Langer, N. 1998, *A&A*, 329, 551 — critical rotation of luminous stars (`eddington`).
* Langer, N. & Kudritzki, R. P. 2014, *A&A*, 564, A52 — spectroscopic HR diagram and ℒ = T<sub>eff</sub><sup>4</sup>/g (`spec_luminosity`).
* Mamajek, E. E., Torres, G., Prša, A. et al. 2015, arXiv:1510.06262 — IAU 2015 Resolution B2, bolometric magnitude scale (`logL2Mbol`, `Mbol2logL`).
* Prša, A., Harmanec, P., Torres, G. et al. 2016, *AJ*, 152, 41 — IAU 2015 Resolution B3, nominal solar values (tutorial, Sect. 3.1).
* Raskin, G., van Winckel, H., Hensberge, H. et al. 2011, *A&A*, 526, A69 — the HERMES spectrograph (tutorial, Sect. 2.1).
* Repolust, T., Puls, J. & Herrero, A. 2004, *A&A*, 415, 349 — centrifugal correction of log g (`logg_correction`).
