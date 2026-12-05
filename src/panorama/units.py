"""
Physical conversions and derived stellar quantities for the spectroscopic
analysis of (massive) stars.

Conventions shared by every function in this module:
    - Wavelengths are in Angstroms (Å).
    - Velocities are in km/s. Positive radial velocities correspond to a
      receding source (redshift).
    - Radii, masses and luminosities are in solar units (R☉, M☉, L☉) and use
      the IAU 2015 nominal solar values provided by astropy.
    - Surface gravities are given as log10(g / [cm s^-2]), and accelerations
      are given in cm/s^2.
    - Names ending in '_eff' refer to the effective gravity, which is reduced
      by rotation and/or radiation pressure. Names ending in '_newton' refer to
      the Newtonian gravity GM/R^2. The names 'g_cen' and 'g_rad' denote the
      centrifugal and radiative accelerations, so that
      g_newton = g_eff + g_cen + g_rad.
    - The functions that derive masses, luminosities or Eddington quantities
      ('loggradius2mass', 'spec_luminosity', 'eddington') take the Newtonian
      gravity 'logg_newton'. A fitted (effective) gravity 'logg_eff' must
      therefore first be corrected with 'logg_correction'.
    - All functions take scalar inputs. They return Python floats or
      dictionaries of Python floats, with booleans for flags.
    - All functions validate their inputs with '_check_real' and, for booleans,
      '_check_bool' (see 'support/units/units_support.py') before any
      computation. Wrong types raise TypeError, and non-finite or out-of-range
      values raise ValueError.
"""

from __future__ import annotations

# ========================================================================
# ============================== WAVELENGTH ==============================
# ========================================================================

# ==============================
def wl2kmps(
            dwl : int | float,
            wl0 : int | float
    ) -> float:
    """
    Convert a wavelength shift into a radial velocity (non-relativistic Doppler formula).

    ----------
    Parameters
    ----------
        dwl : int | float
            Wavelength shift Δλ = λ_obs - λ_0 between the observed and the rest
            wavelengths, in Angstroms. Positive values correspond to redshifts,
            i.e. to a receding source. The shift must satisfy -λ_0 < Δλ < λ_0,
            which ensures a positive observed wavelength and |v| < c.

        wl0 : int | float
            Rest wavelength λ_0, in Angstroms, which is the reference for the
            shift. It must be positive.

    -------
    Returns
    -------
        dkmps : float
            Radial velocity in km/s. Positive values correspond to a
            receding source.

    ------
    Raises
    ------
        TypeError
            If any input is not a real number.

        ValueError
            If any input is not finite, 'wl0' is not positive, or 'dwl' is
            outside (-wl0, wl0).

    -----
    Notes
    -----
        - The conversion uses the first-order (non-relativistic) Doppler
          formula:
                v = (Δλ / λ_0) * c
          where c = 299792.458 km/s is the speed of light.

        - The relative error of this approximation grows as ~β/2, where
          β = v/c. Therefore, a warning is issued when |v| >= 1% of c, and
          'wl2kmps_rel' should be used in this regime. Shifts with |Δλ| >= λ_0
          imply |v| >= c and are rejected.

        - Δλ and λ_0 must refer to the same medium, either both in air or
          both in vacuum (see 'air2vac' and 'vac2air').

        - The inverse conversion is 'kmps2wl'.
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PYTHON #####
    from astropy import constants as cte
    import warnings


    # ##### PANORAMA #####
    from .support.package.package_style import _PanoramaUserWarning
    from .support.units.units_support import _check_real


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    dwl = _check_real(dwl, "dwl", "Wavelength shift", "in Å")
    #
    wl0 = _check_real(wl0, "wl0", "Rest wavelength", "in Å", "positive")
    #
    if not -wl0 < dwl < wl0:  # Positive observed wavelength, and |v| < c in the first-order formula
        raise ValueError(f"Wavelength shift 'dwl' must satisfy -wl0 < dwl < wl0 (positive observed wavelength and |v| < c; use 'wl2kmps_rel' for large shifts). Got dwl = {dwl} Å and wl0 = {wl0} Å.")


    # ####################  COMPUTATION  ####################
    # ##########  FORMULA  ##########
    c_kms = cte.c.value / 1000  # Speed of light, from m/s to km/s
    dkmps = (dwl / wl0) * c_kms  # v = (Δλ / λ0) * c


    # ##########  CHECKS  ##########
    if abs(dkmps) / c_kms >= 0.01:  # Error of the first-order formula ≳ 0.5%
        warnings.warn(
                      f"Computed radial velocity {dkmps} km/s "
                      "is >= 1% of the speed of light. Consider using "
                      "the relativistic conversion ('wl2kmps_rel').",
                      _PanoramaUserWarning,
                      stacklevel=2  # Point the warning to the caller
                     )


    # ####################  OUTPUT  ####################
    return float(dkmps)




# ==============================
def kmps2wl(
            dkmps : int | float,
            wl0   : int | float
    ) -> float:
    """
    Convert a radial velocity into a wavelength shift (non-relativistic Doppler formula).

    ----------
    Parameters
    ----------
        dkmps : int | float
            Radial velocity in km/s. Positive values correspond to a
            receding source (redshift). The velocity must satisfy |v| < c.

        wl0 : int | float
            Rest wavelength λ_0, in Angstroms, which is the reference for the
            shift. It must be positive.

    -------
    Returns
    -------
        dwl : float
            Wavelength shift Δλ = λ_obs - λ_0 between the observed and the rest
            wavelengths, in Angstroms.

    ------
    Raises
    ------
        TypeError
            If any input is not a real number.

        ValueError
            If any input is not finite, |v| >= c, or 'wl0' is not positive.

    -----
    Notes
    -----
        - The conversion uses the first-order (non-relativistic) Doppler
          formula:
                Δλ = (v / c) * λ_0
          where c = 299792.458 km/s is the speed of light.

        - A warning is issued when |v| >= 1% of c. In this regime,
          'kmps2wl_rel' should be used instead.

        - The same conversion expresses velocity widths, e.g. v sin i, the
          macroturbulent velocity or the instrumental FWHM (full width at half
          maximum), in wavelength units at a given line.

        - The inverse conversion is 'wl2kmps'.
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PYTHON #####
    from astropy import constants as cte
    import warnings


    # ##### PANORAMA #####
    from .support.package.package_style import _PanoramaUserWarning
    from .support.units.units_support import _check_real


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    c_kms = cte.c.value / 1000  # Speed of light, from m/s to km/s
    dkmps = _check_real(dkmps, "dkmps", "Radial velocity", "in km/s", (-c_kms, c_kms, "()"))  # |v| < c
    #
    wl0 = _check_real(wl0, "wl0", "Rest wavelength", "in Å", "positive")


    # ##########  CHECKS  ##########
    if abs(dkmps) / c_kms >= 0.01:  # Error of the first-order formula ≳ 0.5%
        warnings.warn(
                      f"Radial velocity 'dkmps' = {dkmps} km/s "
                      "is >= 1% of the speed of light. Consider "
                      "using the relativistic conversion ('kmps2wl_rel').",
                      _PanoramaUserWarning,
                      stacklevel=2  # Point the warning to the caller
                     )


    # ####################  COMPUTATION  ####################
    dwl = (dkmps / c_kms) * wl0  # Δλ = (v / c) * λ0


    # ####################  OUTPUT  ####################
    return float(dwl)




# ==============================
def wl2kmps_rel(
                dwl : int | float,
                wl0 : int | float
    ) -> float:
    """
    Convert a wavelength shift into a radial velocity (relativistic Doppler formula).

    ----------
    Parameters
    ----------
        dwl : int | float
            Wavelength shift Δλ = λ_obs - λ_0 between the observed and the rest
            wavelengths, in Angstroms. Positive values correspond to redshifts,
            i.e. to a receding source. The observed wavelength λ_obs = λ_0 + Δλ
            must be positive.

        wl0 : int | float
            Rest wavelength λ_0, in Angstroms, which is the reference for the
            shift. It must be positive.

    -------
    Returns
    -------
        dkmps : float
            Radial velocity in km/s. Positive values correspond to a
            receding source.

    ------
    Raises
    ------
        TypeError
            If any input is not a real number.

        ValueError
            If any input is not finite, 'wl0' is not positive, the observed
            wavelength λ_0 + Δλ is not positive, or the shift implies
            |β| >= 1 in floating-point arithmetic.

    -----
    Notes
    -----
        - The conversion uses the special-relativistic Doppler formula for
          purely radial motion. With the redshift z = Δλ / λ_0, the formula
          gives:
                β = ((1 + z)^2 - 1) / ((1 + z)^2 + 1)
          where β = v / c, i.e. the velocity is v = β * c.

        - Any positive observed wavelength gives -1 < β < 1. Consequently,
          |β| = 1 can be reached only through floating-point rounding for
          extreme shifts.

        - The transverse Doppler effect, i.e. the time dilation of a source
          moving across the line of sight, is not included. The function
          derives only the radial component of the velocity.

        - This function is the exact inverse of 'kmps2wl_rel' and reduces to
          'wl2kmps' for |v| << c.
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PYTHON #####
    from astropy import constants as cte


    # ##### PANORAMA #####
    from .support.units.units_support import _check_real


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    dwl = _check_real(dwl, "dwl", "Wavelength shift", "in Å")
    #
    wl0 = _check_real(wl0, "wl0", "Rest wavelength", "in Å", "positive")
    #
    if wl0 + dwl <= 0:  # Otherwise (1 + z)^2 would map unphysical shifts onto valid velocities
        raise ValueError(f"Wavelength shift 'dwl' must be greater than -wl0 (the observed wavelength wl0 + dwl must be positive). Got dwl = {dwl} Å and wl0 = {wl0} Å.")


    # ####################  COMPUTATION  ####################
    # ##########  FORMULA  ##########
    z    = dwl / wl0  # Redshift
    beta = ((1 + z)**2 - 1) / ((1 + z)**2 + 1)  # β = v / c from the relativistic Doppler relation


    # ##########  CHECKS  ##########
    if abs(beta) >= 1:  # Only reachable through floating-point rounding for extreme shifts
        raise ValueError(f"Wavelength shift 'dwl' = {dwl} Å at rest wavelength 'wl0' = {wl0} Å implies |β| = {abs(beta)} >= 1 (faster than or equal to the speed of light); the relativistic Doppler formula is undefined.")


    # ##########  VELOCITY  ##########
    dkmps = beta * cte.c.value / 1000  # v = β * c, with c converted from m/s to km/s


    # ####################  OUTPUT  ####################
    return float(dkmps)




# ==============================
def kmps2wl_rel(
                dkmps : int | float,
                wl0   : int | float
    ) -> float:
    """
    Convert a radial velocity into a wavelength shift (relativistic Doppler formula).

    ----------
    Parameters
    ----------
        dkmps : int | float
            Radial velocity in km/s. Positive values correspond to a
            receding source (redshift). The velocity must satisfy |v| < c.

        wl0 : int | float
            Rest wavelength λ_0, in Angstroms, which is the reference for the
            shift. It must be positive.

    -------
    Returns
    -------
        dwl : float
            Wavelength shift Δλ = λ_obs - λ_0 between the observed and the rest
            wavelengths, in Angstroms.

    ------
    Raises
    ------
        TypeError
            If any input is not a real number.

        ValueError
            If any input is not finite, |v| >= c, or 'wl0' is not positive.

    -----
    Notes
    -----
        - The conversion uses the special-relativistic Doppler formula for
          purely radial motion:
                z = sqrt((1 + β) / (1 - β)) - 1
          where β = v / c.

        - The wavelength shift is then Δλ = z * λ_0.

        - This function is the exact inverse of 'wl2kmps_rel' and reduces to
          'kmps2wl' for |v| << c.
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PYTHON #####
    from astropy import constants as cte
    import numpy as np


    # ##### PANORAMA #####
    from .support.units.units_support import _check_real


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    c_kms = cte.c.value / 1000  # Speed of light, from m/s to km/s
    dkmps = _check_real(dkmps, "dkmps", "Radial velocity", "in km/s", (-c_kms, c_kms, "()"))  # |v| < c
    #
    wl0 = _check_real(wl0, "wl0", "Rest wavelength", "in Å", "positive")


    # ####################  COMPUTATION  ####################
    beta = dkmps / c_kms  # β = v / c
    z    = np.sqrt((1 + beta) / (1 - beta)) - 1  # Relativistic redshift
    dwl  = z * wl0  # Δλ = z * λ0


    # ####################  OUTPUT  ####################
    return float(dwl)




# ==============================
def vac2air(
            wl_vac : int | float
    ) -> float:
    """
    Convert a vacuum wavelength into an air wavelength (Edlén 1966 refractive index).

    ----------
    Parameters
    ----------
        wl_vac : int | float
            Vacuum wavelength, in Angstroms. It must be positive.

    -------
    Returns
    -------
        wl_air : float
            Wavelength in standard air, in Angstroms.

    ------
    Raises
    ------
        TypeError
            If 'wl_vac' is not a real number.

        ValueError
            If 'wl_vac' is not finite or not positive, or if it lies at a
            pole of the Edlén (1966) formula, where the refractive index is
            non-physical.

    -----
    Notes
    -----
        - The conversion uses the Edlén (1966) dispersion formula for the
          refractive index of standard air (15 °C, 101325 Pa, dry, 0.03% CO2):
                n = 1 + 1e-8 * (8342.13 + 2406030 / (130 - s^2) + 15997 / (38.9 - s^2))
          where s = 1e4 / λ_vac is the vacuum wavenumber in μm^-1.

        - The air wavelength is λ_air = λ_vac / n. Since n - 1 ≈ 2.8e-4 in the
          optical, the difference λ_vac - λ_air is ≈ 1.2 Å at 4500 Å and
          ≈ 1.8 Å at 6563 Å. If the conversion is ignored, this difference
          produces a radial-velocity offset of ≈ 80-85 km/s.

        - The formula is accurate in the range 2000-10000 Å, and a warning is
          issued outside this range. Below 2000 Å, wavelengths are
          conventionally quoted in vacuum. In addition, the formula diverges
          near 1603 Å, where s^2 = 38.9.

        - A typical application is the comparison of line lists or synthetic
          spectra with ground-based spectra, or vice versa. The former are
          often given in vacuum, whereas the latter are usually given in air.

        - The inverse conversion is 'air2vac'.

    ----------
    References
    ----------
        - Edlén, B. 1966, Metrologia, 2, 71.
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PYTHON #####
    import warnings


    # ##### PANORAMA #####
    from .support.package.package_style import _PanoramaUserWarning
    from .support.units.units_support import _check_real, _edlen_refractive_index


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    wl_vac = _check_real(wl_vac, "wl_vac", "Vacuum wavelength", "in Å", "positive")


    # ##########  CHECKS  ##########
    if wl_vac < 2000 or wl_vac > 10000:  # Validity range of the Edlén (1966) formula
        warnings.warn(
                      f"Vacuum wavelength 'wl_vac' = {wl_vac} Å is outside "
                      "the range 2000-10000 Å; the conversion may be inaccurate.",
                      _PanoramaUserWarning,
                      stacklevel=2  # Point the warning to the caller
                     )


    # ####################  COMPUTATION  ####################
    n      = _edlen_refractive_index(wl_vac)  # Evaluated at the vacuum wavenumber
    wl_air = wl_vac / n  # λ_air = λ_vac / n


    # ####################  OUTPUT  ####################
    return float(wl_air)




# ==============================
def air2vac(
            wl_air : int | float
    ) -> float:
    """
    Convert an air wavelength into a vacuum wavelength (Edlén 1966 refractive index).

    ----------
    Parameters
    ----------
        wl_air : int | float
            Wavelength in standard air, in Angstroms. It must be positive.

    -------
    Returns
    -------
        wl_vac : float
            Vacuum wavelength, in Angstroms.

    ------
    Raises
    ------
        TypeError
            If 'wl_air' is not a real number.

        ValueError
            If 'wl_air' is not finite or not positive, or if the iteration
            reaches a pole of the Edlén (1966) formula, where the refractive
            index is non-physical.

    -----
    Notes
    -----
        - The conversion uses the Edlén (1966) dispersion formula for the
          refractive index of standard air (15 °C, 101325 Pa, dry, 0.03% CO2):
                n = 1 + 1e-8 * (8342.13 + 2406030 / (130 - s^2) + 15997 / (38.9 - s^2))
          where s = 1e4 / λ_vac is the vacuum wavenumber in μm^-1.

        - The vacuum wavelength is λ_vac = λ_air * n(λ_vac). Since n depends on
          the unknown λ_vac, the equation is solved by fixed-point iteration
          starting from λ_vac = λ_air. Each iteration reduces the error by a
          factor of ~1e-5. Therefore, five iterations make 'air2vac' the
          inverse of 'vac2air' to floating-point precision in the range
          2000-10000 Å.

        - The formula is accurate in the range 2000-10000 Å, and a warning is
          issued outside this range.

        - The inverse conversion is 'vac2air'.

    ----------
    References
    ----------
        - Edlén, B. 1966, Metrologia, 2, 71.
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PYTHON #####
    import warnings


    # ##### PANORAMA #####
    from .support.package.package_style import _PanoramaUserWarning
    from .support.units.units_support import _check_real, _edlen_refractive_index


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    wl_air = _check_real(wl_air, "wl_air", "Air wavelength", "in Å", "positive")


    # ##########  CHECKS  ##########
    if wl_air < 2000 or wl_air > 10000:  # Validity range of the Edlén (1966) formula
        warnings.warn(
                      f"Air wavelength 'wl_air' = {wl_air} Å is outside "
                      "the range 2000-10000 Å; the conversion may be inaccurate.",
                      _PanoramaUserWarning,
                      stacklevel=2  # Point the warning to the caller
                     )


    # ####################  COMPUTATION  ####################
    wl_vac = wl_air  # Initial guess (n - 1 ≈ 3e-4)
    for _ in range(5):  # Fixed-point iteration: n must be evaluated at the vacuum wavenumber
        wl_vac = wl_air * _edlen_refractive_index(wl_vac)  # λ_vac = λ_air * n(λ_vac)


    # ####################  OUTPUT  ####################
    return float(wl_vac)




# ======================================================================
# ============================== VELOCITY ==============================
# ======================================================================

# ==============================
def R2kmps(
           R : int | float
    ) -> float:
    """
    Convert a spectral resolving power into a velocity resolution limit.

    ----------
    Parameters
    ----------
        R : int | float
            Spectral resolving power R = λ / Δλ (dimensionless), where Δλ is
            the FWHM of the instrumental profile. It must be positive.

    -------
    Returns
    -------
        limit_kmps : float
            Velocity resolution limit 1.32 * c / R, in km/s.

    ------
    Raises
    ------
        TypeError
            If 'R' is not a real number.

        ValueError
            If 'R' is not finite or not positive.

    -----
    Notes
    -----
        - The ratio c / R is the velocity FWHM (full width at half maximum) of
          the instrumental profile.

        - The factor 1.32 is an empirical scaling related to the Fourier
          transform of the line profile. Multiplied by c / R, it gives the
          smallest velocity that can be considered resolved, e.g. the lower
          limit of a measurable line broadening such as v sin i. The function
          'kmps2R' gives the inverse relation with the same factor.

        - For example, R = 46000, typical of the FIES medium-resolution
          mode, gives ≈ 8.6 km/s.
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PYTHON #####
    from astropy import constants as cte


    # ##### PANORAMA #####
    from .support.units.units_support import _check_real


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    R = _check_real(R, "R", "Spectral resolving power", "dimensionless", "positive")


    # ####################  COMPUTATION  ####################
    limit_kmps = 1.32 * (cte.c.value / 1000) / R  # Empirical factor 1.32 times the velocity FWHM c / R (c in km/s)


    # ####################  OUTPUT  ####################
    return float(limit_kmps)




# ==============================
def kmps2R(
           limit_kmps : int | float
    ) -> float:
    """
    Convert a velocity resolution limit into the spectral resolving power required to reach it.

    ----------
    Parameters
    ----------
        limit_kmps : int | float
            Velocity resolution limit in km/s. It must be positive.

    -------
    Returns
    -------
        R : float
            Spectral resolving power R = λ / Δλ (dimensionless) required to
            resolve 'limit_kmps'.

    ------
    Raises
    ------
        TypeError
            If 'limit_kmps' is not a real number.

        ValueError
            If 'limit_kmps' is not finite or not positive.

    -----
    Notes
    -----
        - This function is the exact inverse of 'R2kmps' and uses the same
          empirical factor:
                R = 1.32 * c / v

        - The function identifies the instruments that can resolve a given
          broadening. For example, kmps2R(10) ≈ 39600 for v sin i = 10 km/s.
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PYTHON #####
    from astropy import constants as cte


    # ##### PANORAMA #####
    from .support.units.units_support import _check_real


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    limit_kmps = _check_real(limit_kmps, "limit_kmps", "Velocity resolution limit", "in km/s", "positive")


    # ####################  COMPUTATION  ####################
    R = 1.32 * (cte.c.value / 1000) / limit_kmps  # Inverse of 'R2kmps' (c in km/s)


    # ####################  OUTPUT  ####################
    return float(R)




# ==============================
def vthermal(
             teff        : int | float,
             atomic_mass : int | float,
             vmic        : int | float = 0.
    ) -> dict[str, float]:
    """
    Compute the thermal velocity of an ion and its combination with microturbulence.

    ----------
    Parameters
    ----------
        teff : int | float
            Temperature of the line-forming region in Kelvin (K). The effective
            temperature is usually adopted as a representative value. It must
            be positive.

        atomic_mass : int | float
            Atomic mass A of the absorbing species in atomic mass units (u).
            Typical values are 1.008 (H), 4.003 (He), 12.011 (C), 14.007 (N),
            15.999 (O), 24.305 (Mg), 28.086 (Si) and 55.845 (Fe). It must be
            positive.

        vmic : int | float, optional
            Microturbulent velocity ξ in km/s. It must be non-negative.
            Default is 0.

    -------
    Returns
    -------
        results_dict : dict[str, float]
            A dictionary containing the following key-value pairs:
                - 'teff' : float
                    Temperature in K (input value).

                - 'atomic_mass' : float
                    Atomic mass in u (input value).

                - 'vmic' : float
                    Microturbulent velocity in km/s (input value).

                - 'v_th' : float
                    Thermal velocity in km/s, defined as the most probable
                    speed.

                - 'v_doppler' : float
                    Total Doppler velocity in km/s, combining thermal and
                    microturbulent motions in quadrature.

    ------
    Raises
    ------
        TypeError
            If any input is not a real number.

        ValueError
            If any input is not finite, 'teff' or 'atomic_mass' is not
            positive, or 'vmic' is negative.

    -----
    Notes
    -----
        - The thermal velocity is the most probable speed of a
          Maxwell-Boltzmann distribution:
                v_th = sqrt(2 * k_B * T / (A * m_u))
          where A is the atomic mass in u, m_u is the atomic mass unit, T is
          the temperature and k_B is the Boltzmann constant.

        - The total Doppler velocity adds microturbulence in quadrature,
          assuming that both motions have Gaussian velocity distributions:
                v_D = sqrt(v_th^2 + ξ^2)

        - The Doppler width of a line is Δλ_D = (v_D / c) * λ_0, which follows
          from 'kmps2wl'. The corresponding Gaussian FWHM is
          2 * sqrt(ln 2) * Δλ_D.

        - Macroturbulence is excluded by design. Thermal and microturbulent
          motions broaden the line absorption coefficient. They therefore enter
          the radiative transfer and change the equivalent width. In contrast,
          macroturbulence, like rotation, is applied as a convolution of the
          emergent flux profile and leaves the equivalent width unchanged. In
          addition, its usual radial-tangential profile is not Gaussian, so it
          must not be added in quadrature to v_D.

        - In OB stars, thermal broadening is relevant only for the light
          elements H and He. For example, v_th(H, 30 kK) ≈ 22 km/s, whereas
          v_th(Si, 30 kK) ≈ 4 km/s. The widths of metal lines are therefore
          dominated by rotation and macroturbulence.
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PYTHON #####
    from astropy import constants as cte
    import numpy as np


    # ##### PANORAMA #####
    from .support.units.units_support import _check_real


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    teff = _check_real(teff, "teff", "Effective temperature", "in K", "positive")
    #
    atomic_mass = _check_real(atomic_mass, "atomic_mass", "Atomic mass", "in u", "positive")
    #
    vmic = _check_real(vmic, "vmic", "Microturbulent velocity", "in km/s", "non-negative")


    # ##########  DICTIONARY  ##########
    results_dict = {
                    'teff'        : teff,
                    'atomic_mass' : atomic_mass,
                    'vmic'        : vmic,
                    'v_th'        : np.nan,
                    'v_doppler'   : np.nan,
                   }


    # ####################  COMPUTATION  ####################
    # ##########  THERMAL VELOCITY  ##########
    v_th = np.sqrt(2 * cte.k_B.value * teff / (atomic_mass * cte.u.value)) / 1000  # Most probable speed, from m/s to km/s


    # ##########  TOTAL DOPPLER VELOCITY  ##########
    v_doppler = np.sqrt(v_th**2 + vmic**2)  # Thermal and microturbulent motions added in quadrature


    # ####################  OUTPUT  ####################
    results_dict.update({
                         'v_th'      : float(v_th),
                         'v_doppler' : float(v_doppler),
                        })
    return results_dict




# ==============================
def vescape(
            mass   : int | float,
            radius : int | float,
            gamma  : int | float = 0.,
            vsini  : int | float = 0.
    ) -> dict[str, float]:
    """
    Compute the Newtonian and effective (radiation- and rotation-corrected) photospheric escape velocities of a star.

    ----------
    Parameters
    ----------
        mass : int | float
            Stellar mass in solar masses. It must be positive.

        radius : int | float
            Stellar radius in solar radii. It must be positive.

        gamma : int | float, optional
            Electron-scattering Eddington factor Γ_e (dimensionless), which can
            be computed with 'eddington'. It must lie in [0, 1). Default is 0.

        vsini : int | float, optional
            Projected rotational velocity v sin i in km/s. It must be
            non-negative. Default is 0.

    -------
    Returns
    -------
        results_dict : dict[str, float]
            A dictionary containing the following key-value pairs:
                - 'mass' : float
                    Stellar mass in solar masses.

                - 'radius' : float
                    Stellar radius in solar radii.

                - 'gamma' : float
                    Electron-scattering Eddington factor Γ_e.

                - 'vsini' : float
                    Projected rotational velocity in km/s.

                - 'v_esc' : float
                    Newtonian escape velocity in km/s.

                - 'v_esc_rad' : float
                    Escape velocity corrected for the radiative acceleration,
                    in km/s.

                - 'v_esc_cen' : float
                    Escape velocity corrected for the projected centrifugal
                    contribution, in km/s.

                - 'v_esc_eff' : float
                    Escape velocity corrected for both the radiative and the
                    projected centrifugal contributions, in km/s. It is NaN if
                    'vsini' is not smaller than 'v_esc_rad'.

    ------
    Raises
    ------
        TypeError
            If any input is not a real number.

        ValueError
            If any input is not finite, 'mass' or 'radius' is not positive,
            'vsini' is negative, 'gamma' is not in [0, 1), or 'vsini' is not
            smaller than the Newtonian escape velocity.

    -----
    Notes
    -----
        1. ESCAPE VELOCITIES
            - Newtonian escape velocity:
                v_esc = sqrt(2 * G * M / R)

            - Radiation-corrected escape velocity:
                v_esc_rad = sqrt(2 * G * M * (1 - Γ_e) / R)

            - Rotation-corrected escape velocity, based on the projected
              rotational velocity:
                v_esc_cen = sqrt(v_esc^2 - (v sin i)^2)

            - Combined radiation- and rotation-corrected escape velocity:
                v_esc_eff = sqrt(v_esc_rad^2 - (v sin i)^2)

            - If v sin i >= v_esc_rad, radiation and rotation together
              exceed gravity and v_esc_eff is undefined. A warning is then
              issued and 'v_esc_eff' is set to NaN, as 'logg_eff' in
              'eddington' beyond the ΩΓ limit. The other velocities are still
              returned.

        2. ROTATIONAL VELOCITY
            - The rotational correction uses vsini as a proxy for the
              equatorial rotational velocity. It therefore represents a
              projected estimate rather than the true centrifugal correction.

            - A physically consistent rotational correction requires the
              equatorial rotational velocity and an appropriate prescription
              for the stellar geometry and for the gravitational and
              centrifugal potentials.

    ----------
    References
    ----------
        - Lamers, H. J. G. L. M., Snow, T. P. & Lindholm, D. M. 1995,
          ApJ, 455, 269.
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PYTHON #####
    from astropy import constants as cte
    from astropy import units as u
    import numpy as np
    import warnings


    # ##### PANORAMA #####
    from .support.package.package_style import _PanoramaUserWarning
    from .support.units.units_support import _check_real


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    mass = _check_real(mass, "mass", "Stellar mass", "in M☉", "positive")
    #
    radius = _check_real(radius, "radius", "Stellar radius", "in R☉", "positive")
    #
    gamma = _check_real(gamma, "gamma", "Eddington factor", "dimensionless", (0., 1., "[)"))
    #
    vsini = _check_real(vsini, "vsini", "Projected rotational velocity", "in km/s", "non-negative")


    # ##########  DICTIONARY  ##########
    results_dict = {
                    'mass'      : mass,
                    'radius'    : radius,
                    'gamma'     : gamma,
                    'vsini'     : vsini,
                    'v_esc'     : np.nan,
                    'v_esc_rad' : np.nan,
                    'v_esc_cen' : np.nan,
                    'v_esc_eff' : np.nan,
                   }


    # ####################  COMPUTATION  ####################
    # ##########  NEWTONIAN  ##########
    v_esc = np.sqrt(2 * cte.G * mass * u.Msun / (radius * u.Rsun)).to(u.km / u.s)  # v_esc = sqrt(2GM / R)


    # ##########  RADIATION-CORRECTED  ##########
    v_esc_rad = v_esc * np.sqrt(1 - gamma)  # Effective mass M (1 - Γ_e)


    # ##########  CENTRIFUGAL-CORRECTED  ##########
    v_rot = vsini * u.km / u.s
    if v_rot >= v_esc:  # The square root below would be undefined
        raise ValueError(f"Projected rotational velocity 'vsini' must be smaller than the Newtonian escape velocity ({v_esc.value:.2f} km/s). Got {vsini} km/s.")
    v_esc_cen = np.sqrt(v_esc**2 - v_rot**2)


    # ##########  EFFECTIVE (RADIATION + ROTATION)  ##########
    if v_rot < v_esc_rad:
        v_esc_eff = np.sqrt(v_esc_rad**2 - v_rot**2)
    else:  # Radiation and rotation together exceed gravity: undefined, as 'logg_eff' in 'eddington'
        warnings.warn(
                      f"Projected rotational velocity 'vsini' = {vsini} km/s is not smaller than the "
                      f"radiation-corrected escape velocity ({v_esc_rad.value:.2f} km/s); 'v_esc_eff' is undefined and set to NaN.",
                      _PanoramaUserWarning,
                      stacklevel=2  # Point the warning to the caller
                     )
        v_esc_eff = np.nan * u.km / u.s


    # ####################  OUTPUT  ####################
    results_dict.update({
                         'v_esc'     : float(v_esc.value),
                         'v_esc_rad' : float(v_esc_rad.value),
                         'v_esc_cen' : float(v_esc_cen.value),
                         'v_esc_eff' : float(v_esc_eff.value),
                        })

    return results_dict




# ================================================================================
# ============================== STELLAR PARAMETERS ==============================
# ================================================================================

# ==============================
def teffradius2logL(
                    teff   : int | float,
                    radius : int | float
    ) -> float:
    """
    Compute the bolometric luminosity from the effective temperature and radius (Stefan-Boltzmann law).

    ----------
    Parameters
    ----------
        teff : int | float
            Effective temperature in Kelvin (K). It must be positive.

        radius : int | float
            Stellar radius in solar radii. It must be positive.

    -------
    Returns
    -------
        logL : float
            Bolometric luminosity, log10(L / L☉).

    ------
    Raises
    ------
        TypeError
            If any input is not a real number.

        ValueError
            If any input is not finite or not positive.

    -----
    Notes
    -----
        - The luminosity follows from the Stefan-Boltzmann law:
                L = 4 * π * R^2 * σ * T_eff^4
          where σ is the Stefan-Boltzmann constant.

        - L☉ is the IAU 2015 nominal solar luminosity, 3.828e26 W. Together
          with the nominal R☉, it implies T_eff,☉ ≈ 5772 K.

        - The inverse function is 'logLteff2radius'.
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PYTHON #####
    from astropy import constants as cte
    from astropy import units as u
    import numpy as np


    # ##### PANORAMA #####
    from .support.units.units_support import _check_real


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    teff = _check_real(teff, "teff", "Effective temperature", "in K", "positive")
    #
    radius = _check_real(radius, "radius", "Stellar radius", "in R☉", "positive")


    # ####################  COMPUTATION  ####################
    lum  = (4 * np.pi * (radius * u.Rsun)**2 * cte.sigma_sb * (teff * u.K)**4).to(u.Lsun)  # Stefan-Boltzmann law
    logL = np.log10(lum.value)


    # ####################  OUTPUT  ####################
    return float(logL)




# ==============================
def logLteff2radius(
                    logL : int | float,
                    teff : int | float
    ) -> float:
    """
    Compute the stellar radius from the bolometric luminosity and effective temperature (Stefan-Boltzmann law).

    ----------
    Parameters
    ----------
        logL : int | float
            Bolometric luminosity, log10(L / L☉).

        teff : int | float
            Effective temperature in Kelvin (K). It must be positive.

    -------
    Returns
    -------
        radius : float
            Stellar radius in solar radii.

    ------
    Raises
    ------
        TypeError
            If any input is not a real number.

        ValueError
            If any input is not finite, or 'teff' is not positive.

    -----
    Notes
    -----
        - The Stefan-Boltzmann law, solved for the radius, gives:
                R = sqrt(L / (4 * π * σ * T_eff^4))
          i.e. R / R☉ = sqrt(L / L☉) * (T_eff,☉ / T_eff)^2.

        - A typical application derives R from a spectroscopic T_eff and a
          photometric luminosity, e.g. one based on a Gaia distance and a
          bolometric correction.

        - The inverse function is 'teffradius2logL'.
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PYTHON #####
    from astropy import constants as cte
    from astropy import units as u
    import numpy as np


    # ##### PANORAMA #####
    from .support.units.units_support import _check_real


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    logL = _check_real(logL, "logL", "Bolometric luminosity", "log10(L / L☉)")
    #
    teff = _check_real(teff, "teff", "Effective temperature", "in K", "positive")


    # ####################  COMPUTATION  ####################
    lum    = (10**logL) * u.Lsun
    radius = np.sqrt(lum / (4 * np.pi * cte.sigma_sb * (teff * u.K)**4)).to(u.Rsun)  # Stefan-Boltzmann law solved for R


    # ####################  OUTPUT  ####################
    return float(radius.value)




# ==============================
def loggradius2mass(
                    logg_newton : int | float,
                    radius      : int | float
    ) -> float:
    """
    Compute the spectroscopic mass from the surface gravity and the radius.

    ----------
    Parameters
    ----------
        logg_newton : int | float
            Newtonian surface gravity GM/R^2, log10(g / [cm s^-2]). It is the
            gravity due to the stellar mass alone, without the reduction by
            rotation or radiation pressure. A fitted (effective) gravity must
            first be corrected with 'logg_correction', and its output
            'logg_newton' is then passed here.

        radius : int | float
            Stellar radius in solar radii. It must be positive.

    -------
    Returns
    -------
        mass : float
            Spectroscopic mass in solar masses.

    ------
    Raises
    ------
        TypeError
            If any input is not a real number.

        ValueError
            If any input is not finite, 10^logg_newton overflows, or
            'radius' is not positive.

    -----
    Notes
    -----
        - The definition of the Newtonian surface gravity, solved for the mass,
          gives:
                M = g * R^2 / G
          i.e. M / M☉ = 10^(log g - log g_☉) * (R / R☉)^2, with
          log g_☉ ≈ 4.438.

        - 'logg_newton' must be the Newtonian gravity. In rotating stars, the
          fitted gravity is reduced by the centrifugal acceleration. It is also
          reduced by radiation pressure if the model atmosphere does not
          include it. Such a reduced gravity underestimates the mass (see
          'logg_correction').

        - Since M ∝ 10^logg_newton * R^2, an error of 0.1 dex in log g alone
          produces an error of ~26% in the mass. In addition, the relative
          error of R enters the mass twice.

        - For part of the OB-star population, spectroscopic masses are
          systematically lower than evolutionary masses. This effect is known
          as the "mass discrepancy" (Herrero et al. 1992).

    ----------
    References
    ----------
        - Herrero, A., Kudritzki, R. P., Vílchez, J. M. et al. 1992,
          A&A, 261, 209.
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PYTHON #####
    from astropy import constants as cte
    from astropy import units as u


    # ##### PANORAMA #####
    from .support.units.units_support import _check_real, _logg2g


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    logg_newton = _check_real(logg_newton, "logg_newton", "Newtonian surface gravity", "log10(g / [cm s^-2])")
    #
    radius = _check_real(radius, "radius", "Stellar radius", "in R☉", "positive")


    # ####################  COMPUTATION  ####################
    g_newton = _logg2g(logg_newton, "logg_newton", "Newtonian surface gravity") * (u.cm / u.s**2)  # Newtonian gravity in cm/s^2
    mass     = (g_newton * (radius * u.Rsun)**2 / cte.G).to(u.Msun)  # M = g * R^2 / G


    # ####################  OUTPUT  ####################
    return float(mass.value)




# ==============================
def logg_correction(
                    logg_eff  : int | float,
                    teff      : int | float,
                    vsini     : int | float,
                    radius    : int | float,
                    H_frac    : int | float = 0.7,
                    radiative : bool = False
    ) -> dict[str, float | bool]:
    """
    Correct an effective surface gravity for the centrifugal and (optionally) the radiative accelerations to obtain the Newtonian gravity.

    ----------
    Parameters
    ----------
        logg_eff : int | float
            Effective surface gravity, log10(g / [cm s^-2]). It is the gravity
            fitted with model atmospheres, which is reduced by rotation and, if
            'radiative' is True, also by radiation pressure.

        teff : int | float
            Effective temperature in Kelvin (K). It must be positive. It enters
            only the radiative term, but it is validated even if 'radiative' is
            False.

        vsini : int | float
            Projected rotational velocity in km/s. It must be non-negative. A
            value of 0, with 'radiative=True', restricts the correction to the
            radiative term.

        radius : int | float
            Stellar radius in solar radii. It must be positive.

        H_frac : int | float, optional
            Hydrogen mass fraction X, in [0, 1]. It enters only the radiative
            term. Default is 0.7 (approximately solar).

        radiative : bool, optional
            If False, only the centrifugal correction is applied, as required
            for gravities fitted with model atmospheres that include radiation
            pressure, e.g. FASTWIND, CMFGEN, TLUSTY or ATLAS. If True, the
            radiative acceleration on free electrons is also added, which is
            required only for gravities that do not include the radiative
            support (see Notes 3). Default is False.

    -------
    Returns
    -------
        results_dict : dict[str, float | bool]
            A dictionary containing the following key-value pairs:
                - 'logg_eff' : float
                    Effective surface gravity, log10(g / [cm s^-2]) (input
                    value).

                - 'teff' : float
                    Effective temperature in K (input value).

                - 'vsini' : float
                    Projected rotational velocity in km/s (input value).

                - 'radius' : float
                    Stellar radius in solar radii (input value).

                - 'H_frac' : float
                    Hydrogen mass fraction X (input value).

                - 'radiative' : bool
                    True if the radiative term is applied (input value).

                - 'g_eff' : float
                    Effective surface gravity, 10^logg_eff, in cm/s^2.

                - 'g_rad' : float
                    Radiative acceleration on free electrons applied in the
                    correction, κ_e * σ * T_eff^4 / c, in cm/s^2. It is 0 if
                    'radiative' is False.

                - 'logg_rad' : float
                    Logarithm of the radiative acceleration,
                    log10(g_rad / [cm s^-2]). It is -inf if 'radiative' is
                    False.

                - 'g_cen' : float
                    Centrifugal acceleration (v sin i)^2 / R, in cm/s^2. It is
                    0 if vsini = 0.

                - 'logg_cen' : float
                    Logarithm of the centrifugal acceleration,
                    log10(g_cen / [cm s^-2]). It is -inf if vsini = 0.

                - 'g_newton' : float
                    Newtonian gravity, g_eff + g_rad + g_cen, in cm/s^2.

                - 'logg_newton' : float
                    Corrected (Newtonian) surface gravity,
                    log10(g_newton / [cm s^-2]).

                - 'dlogg' : float
                    Total applied correction, logg_newton - logg_eff, in dex.
                    It is non-negative.

    ------
    Raises
    ------
        TypeError
            If any input is not a real number, or 'radiative' is not a
            boolean.

        ValueError
            If any input is not finite, 'teff' or 'radius' is not positive,
            'vsini' is negative, 'H_frac' is outside [0, 1], or the computed
            accelerations are not finite.

    -----
    Notes
    -----
        1. CORRECTION
            - The centrifugal and radiative accelerations partly counteract
              gravity. Therefore, they are added linearly to the effective
              gravity:
                    g_newton = g_eff + g_rad + g_cen
              Because the corrections combine linearly in acceleration, their
              values in dex are not additive. The two terms must therefore be
              compared through 'g_rad' and 'g_cen', or through 'logg_rad' and
              'logg_cen'.

            - Each term can be applied separately. The default
              'radiative=False' gives only the centrifugal correction, whereas
              'vsini=0' with 'radiative=True' gives only the radiative
              correction.

        2. CENTRIFUGAL TERM
            - Plane-parallel model atmospheres fitted to a rotating star yield
              an effective gravity reduced by the centrifugal acceleration. The
              first-order statistical correction (Herrero et al. 1992;
              Repolust et al. 2004) is:
                    g_cen = (v sin i)^2 / R

            - Since v sin i <= v_eq, where v_eq is the equatorial rotational
              velocity, g_cen is a lower limit to the equatorial centrifugal
              acceleration. The correction is ~0.01 dex for slow rotators, but
              it can reach ~0.1 dex for v sin i ≳ 250 km/s in giants and
              supergiants.

        3. RADIATIVE TERM
            - For Thomson scattering in a fully ionized H/He plasma, the
              radiative acceleration on free electrons is:
                    g_rad = κ_e * σ * T_eff^4 / c,   κ_e = σ_T / (2 * m_u) * (1 + X) ≈ 0.2003 * (1 + X) cm^2/g
              where σ is the Stefan-Boltzmann constant and c is the speed of
              light. The acceleration depends only on T_eff and X, not on the
              mass or the radius. It is a lower limit to the total radiative
              acceleration because line and bound-free opacities are neglected.

            - This term must be applied only when 'logg_eff' does not already
              include the radiative support. This is the case when 'logg_eff'
              comes from a model or relation parameterized by the effective
              gravity, g_eff = g_newton * (1 - Γ_e).

            - Model atmospheres that include radiation pressure in the
              hydrostatic equilibrium, e.g. FASTWIND, CMFGEN, TLUSTY or ATLAS,
              return a gravity that is already Newtonian with respect to
              radiation. A further correction would count g_rad twice.
              Therefore, the default is 'radiative=False', and 'radiative=True'
              must be set explicitly only for effective gravities.

            - The term is large for hot, luminous stars. At T_eff = 30 kK,
              g_rad ≈ 520 cm/s^2, which corresponds to a correction of
              ≈ +0.18 dex at log g = 3.0.

        4. RELATION WITH OTHER FUNCTIONS
            - The corrected 'logg_newton' is the input of 'loggradius2mass' for
              spectroscopic masses, 'spec_luminosity' for spectroscopic
              luminosities and 'eddington' for Eddington quantities.

            - When 'logg_newton' is passed to 'eddington' with the same 'vsini'
              and 'H_frac', the result depends on 'radiative'. If 'radiative'
              is True, 'eddington' recovers g_eff = 10^logg_eff. If
              'radiative' is False, 'eddington' returns 10^logg_eff - g_rad,
              i.e. the effective gravity that includes the radiative support
              already accounted for by the model atmosphere.

    ----------
    References
    ----------
        - Herrero, A., Kudritzki, R. P., Vílchez, J. M. et al. 1992,
          A&A, 261, 209.
        - Repolust, T., Puls, J. & Herrero, A. 2004, A&A, 415, 349.
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PYTHON #####
    import numpy as np


    # ##### PANORAMA #####
    from .support.units.units_support import _centrifugal_acceleration, _check_bool, _check_real, _logg2g, _radiative_acceleration


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    logg_eff = _check_real(logg_eff, "logg_eff", "Effective surface gravity", "log10(g / [cm s^-2])")
    #
    teff = _check_real(teff, "teff", "Effective temperature", "in K", "positive")
    #
    vsini = _check_real(vsini, "vsini", "Projected rotational velocity", "in km/s", "non-negative")
    #
    radius = _check_real(radius, "radius", "Stellar radius", "in R☉", "positive")
    #
    H_frac = _check_real(H_frac, "H_frac", "Hydrogen mass fraction", "dimensionless", (0., 1., "[]"))
    #
    _check_bool(radiative, "radiative", "Radiative-correction flag")


    # ##########  DICTIONARY  ##########
    results_dict = {
                    'logg_eff'    : logg_eff,
                    'teff'        : teff,
                    'vsini'       : vsini,
                    'radius'      : radius,
                    'H_frac'      : H_frac,
                    'radiative'   : radiative,
                    'g_eff'       : np.nan,
                    'g_rad'       : np.nan,
                    'logg_rad'    : np.nan,
                    'g_cen'       : np.nan,
                    'logg_cen'    : np.nan,
                    'g_newton'    : np.nan,
                    'logg_newton' : np.nan,
                    'dlogg'       : np.nan,
                   }


    # ####################  COMPUTATION  ####################
    # ##########  ACCELERATIONS  ##########
    g_eff = _logg2g(logg_eff, "logg_eff", "Effective surface gravity")  # Fitted gravity in cm/s^2
    g_cen = _centrifugal_acceleration(vsini, radius)  # (v sin i)^2 / R in cm/s^2
    g_rad = _radiative_acceleration(teff, H_frac) if radiative else 0.  # κ_e * σ * Teff^4 / c in cm/s^2, only if not in the model

    logg_cen = np.log10(g_cen) if g_cen > 0 else -np.inf  # log10(0) = -inf without a NumPy warning
    logg_rad = np.log10(g_rad) if g_rad > 0 else -np.inf


    # ##########  CORRECTED GRAVITY  ##########
    g_newton    = g_eff + g_rad + g_cen  # Accelerations add linearly, not in log space
    logg_newton = np.log10(g_newton)


    # ####################  OUTPUT  ####################
    results_dict.update({
                         'g_eff'       : g_eff,
                         'g_rad'       : g_rad,
                         'logg_rad'    : float(logg_rad),
                         'g_cen'       : g_cen,
                         'logg_cen'    : float(logg_cen),
                         'g_newton'    : float(g_newton),
                         'logg_newton' : float(logg_newton),
                         'dlogg'       : float(logg_newton - logg_eff),
                        })
    return results_dict




# ==============================
def spec_luminosity(
                    teff        : int | float,
                    logg_newton : int | float
    ) -> float:
    """
    Compute the spectroscopic luminosity ℒ = T_eff^4 / g in solar units.

    ----------
    Parameters
    ----------
        teff : int | float
            Effective temperature in Kelvin (K). It must be positive.

        logg_newton : int | float
            Newtonian surface gravity GM/R^2, log10(g / [cm s^-2]). It is the
            gravity due to the stellar mass alone, without the reduction by
            rotation or radiation pressure. A fitted (effective) gravity must
            first be corrected with 'logg_correction', and its output
            'logg_newton' is then passed here.

    -------
    Returns
    -------
        logLspec : float
            Spectroscopic luminosity, log10(ℒ / ℒ☉).

    ------
    Raises
    ------
        TypeError
            If any input is not a real number.

        ValueError
            If any input is not finite, or 'teff' is not positive.

    -----
    Notes
    -----
        - The spectroscopic luminosity is defined as (Langer & Kudritzki 2014):
                ℒ = T_eff^4 / g  ∝  L / M
          ℒ therefore depends only on spectroscopic quantities, and it is
          independent of the distance and the extinction.

        - In solar units, the definition becomes:
                log(ℒ / ℒ☉) = 4 * log(T_eff) - log(g_newton) - [4 * log(T_eff,☉) - log(g_☉)]
          where T_eff,☉ ≈ 5772 K and log g_☉ ≈ 4.438 are derived from the IAU
          2015 nominal solar values. Thus, log ℒ☉ ≈ 10.61, with ℒ in
          K^4 cm^-1 s^2.

        - ℒ is proportional to the electron-scattering Eddington factor:
                Γ_e = κ_e * σ * T_eff^4 / (c * g)  ∝  ℒ
          Thus, Γ_e = 1 corresponds to a fixed value of ℒ, log(ℒ / ℒ☉) ≈ 4.6
          for X = 0.7. In addition, ℒ is the vertical axis of the spectroscopic
          Hertzsprung-Russell diagram (sHRD).

    ----------
    References
    ----------
        - Langer, N. & Kudritzki, R. P. 2014, A&A, 564, A52.
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PYTHON #####
    from astropy import constants as cte
    from astropy import units as u
    import numpy as np


    # ##### PANORAMA #####
    from .support.units.units_support import _check_real


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    teff = _check_real(teff, "teff", "Effective temperature", "in K", "positive")
    #
    logg_newton = _check_real(logg_newton, "logg_newton", "Newtonian surface gravity", "log10(g / [cm s^-2])")


    # ####################  COMPUTATION  ####################
    # ##########  SOLAR REFERENCE  ##########
    teff_sun     = ((cte.L_sun / (4 * np.pi * cte.R_sun**2 * cte.sigma_sb))**0.25).to(u.K).value  # ≈ 5772 K
    logg_sun     = np.log10((cte.G * cte.M_sun / cte.R_sun**2).to(u.cm / u.s**2).value)  # ≈ 4.438
    logLspec_sun = 4 * np.log10(teff_sun) - logg_sun  # ≈ 10.61


    # ##########  SPECTROSCOPIC LUMINOSITY  ##########
    logLspec = 4 * np.log10(teff) - logg_newton - logLspec_sun  # log(ℒ / ℒ☉) with ℒ = Teff^4 / g


    # ####################  OUTPUT  ####################
    return float(logLspec)




# ==============================
def logL2Mbol(
              logL : int | float
    ) -> float:
    """
    Convert a bolometric luminosity into an absolute bolometric magnitude.

    ----------
    Parameters
    ----------
        logL : int | float
            Bolometric luminosity, log10(L / L☉).

    -------
    Returns
    -------
        Mbol : float
            Absolute bolometric magnitude (mag).

    ------
    Raises
    ------
        TypeError
            If 'logL' is not a real number.

        ValueError
            If 'logL' is not finite.

    -----
    Notes
    -----
        - The conversion uses the IAU 2015 Resolution B2 zero point,
          M_bol,☉ = 4.74 mag:
                M_bol = 4.74 - 2.5 * log(L / L☉)

        - The absolute bolometric magnitude is related to the absolute visual
          magnitude M_V through the bolometric correction BC_V,
          M_bol = M_V + BC_V.

        - The inverse conversion is 'Mbol2logL'.

    ----------
    References
    ----------
        - Mamajek, E. E., Torres, G., Prša, A. et al. 2015, arXiv:1510.06262.
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PANORAMA #####
    from .support.units.units_support import _check_real


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    logL = _check_real(logL, "logL", "Bolometric luminosity", "log10(L / L☉)")


    # ####################  COMPUTATION  ####################
    Mbol = 4.74 - 2.5 * logL  # IAU 2015 B2 zero point (Mbol☉ = 4.74 mag)


    # ####################  OUTPUT  ####################
    return float(Mbol)




# ==============================
def Mbol2logL(
              Mbol : int | float
    ) -> float:
    """
    Convert an absolute bolometric magnitude into a bolometric luminosity.

    ----------
    Parameters
    ----------
        Mbol : int | float
            Absolute bolometric magnitude (mag).

    -------
    Returns
    -------
        logL : float
            Bolometric luminosity, log10(L / L☉).

    ------
    Raises
    ------
        TypeError
            If 'Mbol' is not a real number.

        ValueError
            If 'Mbol' is not finite.

    -----
    Notes
    -----
        - The conversion uses the IAU 2015 Resolution B2 zero point,
          M_bol,☉ = 4.74 mag:
                log(L / L☉) = (4.74 - M_bol) / 2.5

        - The inverse conversion is 'logL2Mbol'.

    ----------
    References
    ----------
        - Mamajek, E. E., Torres, G., Prša, A. et al. 2015, arXiv:1510.06262.
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PANORAMA #####
    from .support.units.units_support import _check_real


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    Mbol = _check_real(Mbol, "Mbol", "Absolute bolometric magnitude", "in mag")


    # ####################  COMPUTATION  ####################
    logL = (4.74 - Mbol) / 2.5  # IAU 2015 B2 zero point (Mbol☉ = 4.74 mag)


    # ####################  OUTPUT  ####################
    return float(logL)




# ==============================
def eddington(
              teff        : int | float,
              logg_newton : int | float,
              radius      : int | float,
              mass        : int | float | None = None,
              H_frac      : int | float = 0.7,
              vsini       : int | float = 0.
    ) -> dict[str, float | bool]:
    """
    Compute the Eddington luminosity, Eddington factor, radiative and centrifugal accelerations and effective gravity of a (rotating) star.

    ----------
    Parameters
    ----------
        teff : int | float
            Effective temperature in Kelvin (K). It must be positive.

        logg_newton : int | float
            Newtonian surface gravity GM/R^2, log10(g / [cm s^-2]). It is the
            gravity due to the stellar mass alone, without the reduction by
            rotation or radiation pressure. A fitted (effective) gravity must
            first be corrected with 'logg_correction', and its output
            'logg_newton' is then passed here.

        radius : int | float
            Stellar radius in solar radii. It must be positive.

        mass : int | float | None, optional
            Stellar mass in solar masses. It must be positive if given. If
            None, the spectroscopic mass is derived from 'logg_newton' and
            'radius'. Default is None.

        H_frac : int | float, optional
            Hydrogen mass fraction X, in [0, 1]. Default is 0.7
            (approximately solar).

        vsini : int | float, optional
            Projected rotational velocity in km/s. It must be non-negative.
            Default is 0 (no centrifugal acceleration).

    -------
    Returns
    -------
        results_dict : dict[str, float | bool]
            A dictionary containing the following key-value pairs:
                - 'teff' : float
                    Effective temperature in K (input value).

                - 'logg_newton' : float
                    Newtonian surface gravity, log10(g / [cm s^-2])
                    (input value).

                - 'radius' : float
                    Stellar radius in solar radii (input value).

                - 'mass' : float
                    Stellar mass in solar masses. It is the input value or, if
                    'mass' is None, the spectroscopic mass derived from
                    'logg_newton'.

                - 'H_frac' : float
                    Hydrogen mass fraction X (input value).

                - 'vsini' : float
                    Projected rotational velocity in km/s (input value).

                - 'L_edd' : float
                    Eddington luminosity in solar luminosities.

                - 'L_bol' : float
                    Bolometric luminosity in solar luminosities.

                - 'gamma_e' : float
                    Electron-scattering Eddington factor Γ_e = L_bol / L_edd
                    (dimensionless).

                - 'g_newton' : float
                    Newtonian gravity, 10^logg_newton, in cm/s^2.

                - 'g_cen' : float
                    Centrifugal acceleration (v sin i)^2 / R, in cm/s^2. It is
                    0 if vsini = 0.

                - 'logg_cen' : float
                    Logarithm of the centrifugal acceleration,
                    log10(g_cen / [cm s^-2]). It is -inf if vsini = 0.

                - 'g_rad' : float
                    Radiative acceleration on free electrons in cm/s^2.

                - 'logg_rad' : float
                    Logarithm of the radiative acceleration,
                    log10(g_rad / [cm s^-2]).

                - 'g_eff' : float
                    Effective gravity reduced by radiation and rotation,
                    g_newton - g_rad - g_cen, in cm/s^2. It is negative beyond
                    the ΩΓ limit and equals g_newton - g_rad if vsini = 0.

                - 'logg_eff' : float
                    Effective surface gravity, log10(g_eff / [cm s^-2]). It is
                    NaN if g_eff <= 0.

                - 'eddington_limit' : bool
                    True if the Eddington limit is reached (Γ_e >= 1),
                    False otherwise.

                - 'omega_gamma_limit' : bool
                    True if the ΩΓ limit is reached (g_eff <= 0), False
                    otherwise.

    ------
    Raises
    ------
        TypeError
            If any input is not a real number ('mass' may also be None).

        ValueError
            If any input is not finite, 10^logg_newton overflows, 'teff',
            'radius' or 'mass' is not positive, 'H_frac' is outside [0, 1], or
            'vsini' is negative.

    -----
    Notes
    -----
        1. OPACITY
            - The opacity is assumed to be dominated by electron (Thomson)
              scattering in a fully ionized H/He plasma:
                    κ_e = σ_T / (2 * m_u) * (1 + X) ≈ 0.2003 * (1 + X) cm^2/g
              which gives ≈ 0.34 cm^2/g for X = 0.7.

            - This approximation is valid in the atmospheres of hot, massive
              stars such as OB stars, Wolf-Rayet (WR) stars and luminous blue
              variables (LBVs). Nevertheless, Γ_e is a lower limit to the true
              Eddington factor, which also includes the line and bound-free
              opacities.

        2. MASS
            - If no mass is provided, the spectroscopic mass is used:
                    M = g_newton * R^2 / G
              as in 'loggradius2mass'.

        3. LUMINOSITIES
            - The Eddington luminosity is the luminosity at which the
              radiative acceleration on free electrons equals gravity:
                    L_edd = 4 * π * G * M * c / κ_e

            - The bolometric luminosity follows from the Stefan-Boltzmann law:
                    L_bol = 4 * π * R^2 * σ * T_eff^4

        4. ACCELERATIONS
            - The Newtonian gravity is:
                    g_newton = 10^logg_newton  (in cm/s^2)

            - The radiative acceleration on free electrons uses the same
              expression as 'logg_correction':
                    g_rad = κ_e * σ * T_eff^4 / c

            - The centrifugal acceleration uses the same expression as
              'logg_correction':
                    g_cen = (v sin i)^2 / R

            - The effective gravity, including radiation and rotation, is:
                    g_eff = g_newton - g_rad - g_cen

            - 'logg_newton' must be the Newtonian gravity. The gravity fitted
              to a rotating star with plane-parallel model atmospheres is
              already reduced by the centrifugal acceleration. If the model
              does not include radiation pressure, it is also reduced by g_rad.
              Passing this gravity directly would therefore subtract these
              terms twice. It must first be corrected with
              'logg_correction', with 'radiative=False' for FASTWIND,
              CMFGEN, TLUSTY or ATLAS gravities, and the resulting
              'logg_newton' is then passed here.

            - Since v sin i <= v_eq, where v_eq is the equatorial rotational
              velocity, g_cen is a lower limit to the equatorial centrifugal
              acceleration. Consequently, g_eff is an upper limit to the
              equatorial effective gravity.

        5. LIMITS
            - The Eddington limit is reached when Γ_e >= 1 ('eddington_limit'
              is True).

            - The ΩΓ limit is reached when g_eff <= 0 ('omega_gamma_limit'
              is True). In that case, a warning is issued and 'logg_eff' is
              NaN.

            - When the mass is derived from 'logg_newton', the accelerations
              satisfy g_rad / g_newton = Γ_e and
              g_cen / g_newton = (v sin i)^2 / v_kep^2. Therefore, g_eff <= 0
              is equivalent to the ΩΓ limit (Langer 1997, 1998):
                    Γ_e + (v sin i)^2 / v_kep^2 >= 1
              where v_kep = sqrt(G * M / R) is the Keplerian velocity.

            - A given 'mass' may be inconsistent with 'logg_newton' and
              'radius'. In that case, 'gamma_e', which is based on the mass,
              and 'g_eff', which is based on 'logg_newton', do not satisfy
              g_rad / g_newton = Γ_e exactly.

            - The calculation is a first-order, spherical approximation. The
              argument 'radius' is used as the equatorial radius of a sphere,
              and the radiative flux is assumed to be uniform. This assumption
              neglects the latitudinal temperature distribution of rotating
              stars. Deviations from spherical symmetry and gravity darkening
              are not included, and they are left for the 'rot' module.

    ----------
    References
    ----------
        - Herrero, A., Kudritzki, R. P., Vílchez, J. M. et al. 1992,
          A&A, 261, 209.
        - Langer, N. 1997, ASP Conf. Ser., 120, 83.
        - Langer, N. 1998, A&A, 329, 551.
        - Repolust, T., Puls, J. & Herrero, A. 2004, A&A, 415, 349.
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PYTHON #####
    from astropy import constants as cte
    from astropy import units as u
    import numpy as np
    import warnings


    # ##### PANORAMA #####
    from .support.package.package_style import _PanoramaUserWarning
    from .support.units.units_support import _centrifugal_acceleration, _check_real, _electron_opacity, _logg2g, _radiative_acceleration


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    teff = _check_real(teff, "teff", "Effective temperature", "in K", "positive")
    #
    logg_newton = _check_real(logg_newton, "logg_newton", "Newtonian surface gravity", "log10(g / [cm s^-2])")
    #
    radius = _check_real(radius, "radius", "Stellar radius", "in R☉", "positive")
    #
    mass = _check_real(mass, "mass", "Stellar mass", "in M☉", "positive", allow_none=True)
    #
    H_frac = _check_real(H_frac, "H_frac", "Hydrogen mass fraction", "dimensionless", (0., 1., "[]"))
    #
    vsini = _check_real(vsini, "vsini", "Projected rotational velocity", "in km/s", "non-negative")


    # ##########  DICTIONARY  ##########
    results_dict = {
                    'teff'              : teff,
                    'logg_newton'       : logg_newton,
                    'radius'            : radius,
                    'mass'              : np.nan,
                    'H_frac'            : H_frac,
                    'vsini'             : vsini,
                    'L_edd'             : np.nan,
                    'L_bol'             : np.nan,
                    'gamma_e'           : np.nan,
                    'g_newton'          : np.nan,
                    'g_cen'             : np.nan,
                    'logg_cen'          : np.nan,
                    'g_rad'             : np.nan,
                    'logg_rad'          : np.nan,
                    'g_eff'             : np.nan,
                    'logg_eff'          : np.nan,
                    'eddington_limit'   : None,
                    'omega_gamma_limit' : None,
                   }


    # ####################  PARAMETERS  ####################
    # ##########  ACCELERATIONS  ##########
    # Same helpers as 'logg_correction', so that both functions are always consistent
    g_newton = _logg2g(logg_newton, "logg_newton", "Newtonian surface gravity") * (u.cm / u.s**2)  # Newtonian surface gravity
    g_cen    = _centrifugal_acceleration(vsini, radius) * (u.cm / u.s**2)  # (v sin i)^2 / R
    g_rad    = _radiative_acceleration(teff, H_frac) * (u.cm / u.s**2)  # κ_e * σ * Teff^4 / c

    logg_cen = np.log10(g_cen.value) if g_cen > 0 else -np.inf  # log10(0) = -inf without a NumPy warning
    logg_rad = np.log10(g_rad.value) if g_rad > 0 else -np.inf


    # ##########  UNITS  ##########
    teff   = teff * u.K  # Quantities from here on, so that astropy handles the unit conversions
    radius = radius * u.Rsun
    kappa  = _electron_opacity(H_frac) * (u.cm**2 / u.g)  # κ_e = σ_T / (2 m_u) * (1 + X) cm^2/g


    # ##########  MASS  ##########
    if mass is None:
        mass = loggradius2mass(logg_newton, radius.value) * u.Msun  # Spectroscopic mass: M = g * R^2 / G
    else:
        mass = mass * u.Msun  # Given mass (e.g. evolutionary)


    # ####################  COMPUTATION  ####################
    # ##########  EDDINGTON LUMINOSITY  ##########
    l_edd = ((4 * np.pi * cte.G * mass * cte.c) / kappa).to(u.Lsun)  # L_edd = 4πGMc / κ_e


    # ##########  BOLOMETRIC LUMINOSITY  ##########
    l_bol = (4 * np.pi * radius**2 * cte.sigma_sb * teff**4).to(u.Lsun)  # Stefan-Boltzmann law


    # ##########  EDDINGTON FACTOR (GAMMA)  ##########
    gamma_e = (l_bol / l_edd).decompose()  # Γ_e = L_bol / L_edd (dimensionless)


    # ##########  EFFECTIVE GRAVITY  ##########
    g_eff = g_newton - g_rad - g_cen  # Gravity minus radiative and centrifugal support (negative above the ΩΓ limit)

    if g_eff.value > 0:
        logg_eff = np.log10(g_eff.value)  # g_eff in cm/s^2
    else:  # Logarithm undefined: the star is beyond the ΩΓ limit
        warnings.warn(
                      f"Effective gravity g_eff = {g_eff.value:.3e} cm/s^2 is non-positive. "
                      "The star is beyond the ΩΓ limit; 'logg_eff' is undefined and set to NaN.",
                      _PanoramaUserWarning,
                      stacklevel=2  # Point the warning to the caller
                     )
        logg_eff = np.nan


    # ####################  OUTPUT  ####################
    results_dict.update({
                         'mass'              : float(mass.value),
                         'L_edd'             : float(l_edd.value),
                         'L_bol'             : float(l_bol.value),
                         'gamma_e'           : float(gamma_e.value),
                         'g_newton'          : float(g_newton.value),
                         'g_cen'             : float(g_cen.value),
                         'logg_cen'          : float(logg_cen),
                         'g_rad'             : float(g_rad.value),
                         'logg_rad'          : float(logg_rad),
                         'g_eff'             : float(g_eff.value),
                         'logg_eff'          : float(logg_eff),
                         'eddington_limit'   : bool(gamma_e.value >= 1),  # Python bool, not numpy.bool_
                         'omega_gamma_limit' : bool(g_eff.value <= 0),
                        })
    return results_dict
