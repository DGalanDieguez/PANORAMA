"""
Internal helpers of the 'units' module: validation of the scalar physical
quantities shared by the public functions, and the physical expressions
reused by several of them.

Conventions shared by every function in this module:
    - All functions are private, as indicated by the leading underscore, and
      are not exposed at the package level. The public functions of
      'panorama.units' use them. In addition, every module of PANORAMA uses the
      validation helpers '_check_real', '_check_integer', '_check_bool',
      '_check_string' and '_check_instance'.
    - Validated values and computed quantities are returned as Python
      floats, so that every function works with the same numerical type.
    - Accelerations are in cm/s^2, opacities in cm^2/g, temperatures in K,
      velocities in km/s, radii in solar radii and wavelengths in Angstroms.
    - All functions validate their inputs before computing.
"""

from __future__ import annotations

# ========================================================================
# ============================== VALIDATION ==============================
# ========================================================================

# ==============================
def _check_real(
                value      : object,
                name       : str,
                label      : str,
                unit       : str | None = None,
                constraint : str | tuple[float, float, str] | None = None,
                allow_none : bool = False,
                allow_inf  : bool = False,
                allow_nan  : bool = False
    ) -> float | None:
    """
    Validate a scalar real argument (type, finiteness and physical constraint) and return it as a float.

    ----------
    Parameters
    ----------
        value : object
            Argument to validate.

        name : str
            Name of the argument shown in the error messages, e.g. 'teff'.

        label : str
            Physical quantity represented by the argument, shown in the error
            messages, e.g. 'Effective temperature'.

        unit : str | None, optional
            Unit or meaning shown between parentheses in the type and
            constraint errors (e.g. 'in K', 'dimensionless',
            'log10(g / [cm s^-2])'). Default is None (nothing shown).

        constraint : str | tuple[float, float, str] | None, optional
            Physical constraint on the value. It is 'positive' (> 0),
            'non-negative' (>= 0) or an interval (low, high, bounds), where
            'bounds' is '[]', '[)', '(]' or '()'. Default is None (any finite
            value).

        allow_none : bool, optional
            If True, None is accepted and returned unchanged, as required for
            optional arguments. Default is False.

        allow_inf : bool, optional
            If True, -inf and +inf are accepted. This option is used for open
            wavelength limits in 'spec'. Default is False.

        allow_nan : bool, optional
            If True, NaN is accepted and returned unchanged without checking
            the constraint. NaN then represents an undefined value, e.g. a
            duration when the Sun does not set. Default is False.

    -------
    Returns
    -------
        value : float | None
            The argument as a Python float, or None if it was None and
            'allow_none' is True. The float can be infinite if 'allow_inf' is
            True, or NaN if 'allow_nan' is True.

    ------
    Raises
    ------
        TypeError
            If 'value' is not a real number, or if 'name', 'label', 'unit',
            'constraint', 'allow_none', 'allow_inf' or 'allow_nan' have the
            wrong type. Booleans are rejected, and None is accepted only when
            'allow_none' is True.

        ValueError
            If 'value' is NaN (unless 'allow_nan'), infinite (unless
            'allow_inf'), an integer beyond the floating-point range or does
            not satisfy 'constraint', or if 'name', 'label' or 'constraint'
            are not valid.

    -----
    Notes
    -----
        - Every real argument of PANORAMA is validated with this function
          rather than with inline isinstance checks. Thus, the same argument
          gives the same error messages throughout the package, e.g.:
                >>> Effective temperature 'teff' must be a real number (in K). Got str.
                >>> Effective temperature 'teff' must be positive (in K). Got -5.0.
                >>> Hydrogen mass fraction 'H_frac' must lie in [0, 1] (dimensionless). Got 1.2.
    """

    # ####################  MODULES & PACKAGES  ####################
    import numbers
    import numpy as np


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    for arg_name, arg_value in (("name", name), ("label", label)):
        if not isinstance(arg_value, str):
            raise TypeError(f"Error-message text '{arg_name}' must be a string. Got {type(arg_value).__name__}.")
        elif not arg_value.strip():
            raise ValueError(f"Error-message text '{arg_name}' must be a non-empty string. Got '{arg_value}'.")
    #
    if unit is not None and not isinstance(unit, str):
        raise TypeError(f"Unit text 'unit' must be a string or None. Got {type(unit).__name__}.")
    #
    if constraint is not None:
        if isinstance(constraint, str):
            if constraint not in ("positive", "non-negative"):
                raise ValueError(f"Constraint 'constraint' must be 'positive', 'non-negative' or a (low, high, bounds) tuple. Got '{constraint}'.")
        elif isinstance(constraint, tuple):
            if len(constraint) != 3 or constraint[2] not in ("[]", "[)", "(]", "()"):
                raise ValueError(f"Constraint 'constraint' must be a (low, high, bounds) tuple with bounds '[]', '[)', '(]' or '()'. Got {constraint!r}.")
            elif not all(isinstance(x, numbers.Real) and not isinstance(x, bool) and np.isfinite(x) for x in constraint[:2]) or constraint[0] >= constraint[1]:
                raise ValueError(f"Constraint 'constraint' must have finite real limits with low < high. Got {constraint!r}.")
        else:
            raise TypeError(f"Constraint 'constraint' must be a string, a (low, high, bounds) tuple or None. Got {type(constraint).__name__}.")
    #
    if not isinstance(allow_none, bool):
        raise TypeError(f"None flag 'allow_none' must be a boolean. Got {type(allow_none).__name__}.")
    #
    if not isinstance(allow_inf, bool):
        raise TypeError(f"Infinity flag 'allow_inf' must be a boolean. Got {type(allow_inf).__name__}.")
    #
    if not isinstance(allow_nan, bool):
        raise TypeError(f"NaN flag 'allow_nan' must be a boolean. Got {type(allow_nan).__name__}.")


    # ####################  COMPUTATION  ####################
    # ##########  TYPE  ##########
    if value is None and allow_none:  # Optional argument not given
        return None
    unit_text = f" ({unit})" if unit else ''  # E.g. ' (in K)', shown in the type and constraint errors
    if not isinstance(value, numbers.Real) or isinstance(value, bool):  # numbers.Real also accepts NumPy scalars; bool is excluded explicitly
        none_text = " or None" if allow_none else ''
        raise TypeError(f"{label} '{name}' must be a real number{unit_text}{none_text}. Got {type(value).__name__}.")


    # ##########  FLOAT RANGE  ##########
    try:
        value = float(value)  # Python float (also for NumPy scalars and integers)
    except OverflowError:  # Python integers beyond the floating-point range, e.g. 10**400
        raise ValueError(f"{label} '{name}' must lie within the floating-point range (|x| < ~1.8e308). Got an integer with {len(str(abs(value)))} digits.") from None


    # ##########  FINITENESS  ##########
    if np.isnan(value):
        if allow_nan:  # Undefined value: returned without checking the constraint
            return value
        expected = "must not be NaN" if allow_inf else "must be finite"
        raise ValueError(f"{label} '{name}' {expected}. Got {value}.")
    elif not allow_inf and np.isinf(value):  # ±inf only accepted for open limits
        raise ValueError(f"{label} '{name}' must be finite. Got {value}.")


    # ##########  CONSTRAINT  ##########
    if constraint == "positive" and value <= 0:
        raise ValueError(f"{label} '{name}' must be positive{unit_text}. Got {value}.")
    elif constraint == "non-negative" and value < 0:
        raise ValueError(f"{label} '{name}' must be non-negative{unit_text}. Got {value}.")
    elif isinstance(constraint, tuple):
        low, high, bounds = constraint
        above             = value >= low if bounds[0] == "[" else value > low  # '[': closed lower bound, '(': open
        below             = value <= high if bounds[1] == "]" else value < high  # ']': closed upper bound, ')': open
        if not (above and below):
            raise ValueError(f"{label} '{name}' must lie in {bounds[0]}{low:g}, {high:g}{bounds[1]}{unit_text}. Got {value}.")


    # ####################  OUTPUT  ####################
    return value




# ==============================
def _check_integer(
                   value      : object,
                   name       : str,
                   label      : str,
                   unit       : str | None = None,
                   constraint : str | tuple[float, float, str] | None = None,
                   allow_none : bool = False
    ) -> int | None:
    """
    Validate a scalar integer argument (type and constraint) and return it as a Python int.

    ----------
    Parameters
    ----------
        value : object
            Argument to validate.

        name : str
            Name of the argument shown in the error messages, e.g. 'n_nights'.

        label : str
            Physical quantity or role of the argument, shown in the error
            messages, e.g. 'Number of nights'.

        unit : str | None, optional
            Unit or meaning of the argument, shown between parentheses in the
            type and constraint errors, e.g. 'in characters' or 'UTC hour'.
            Default is None (nothing shown).

        constraint : str | tuple[float, float, str] | None, optional
            Constraint on the value. It is 'positive' (> 0), 'non-negative' (>=
            0), 'non-zero' (!= 0) or an interval (low, high, bounds), where
            'bounds' is '[]', '[)', '(]' or '()'. Default is None (any
            integer).

        allow_none : bool, optional
            If True, None is accepted and returned unchanged, as required for
            optional arguments. Default is False.

    -------
    Returns
    -------
        value : int | None
            The argument as a Python int, or None if it was None and
            'allow_none' is True.

    ------
    Raises
    ------
        TypeError
            If 'value' is not an integer, or if 'name', 'label', 'unit',
            'constraint' or 'allow_none' have the wrong type. Booleans are
            rejected, and None is accepted only when 'allow_none' is True.

        ValueError
            If 'value' does not satisfy 'constraint', or if 'name', 'label' or
            'constraint' are not valid.

    -----
    Notes
    -----
        - Every integer argument of PANORAMA is validated with this function
          rather than with inline isinstance checks. The type check uses
          numbers.Integral, which also accepts NumPy integers, and booleans are
          excluded explicitly.

        - Some constraints cannot be expressed with the options above, e.g. a
          minimum line width of 40 characters. They are checked after the call
          to this function and raise a ValueError with the same message format.
    """

    # ####################  MODULES & PACKAGES  ####################
    import numbers
    import numpy as np


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    for arg_name, arg_value in (("name", name), ("label", label)):
        if not isinstance(arg_value, str):
            raise TypeError(f"Error-message text '{arg_name}' must be a string. Got {type(arg_value).__name__}.")
        elif not arg_value.strip():
            raise ValueError(f"Error-message text '{arg_name}' must be a non-empty string. Got '{arg_value}'.")
    #
    if unit is not None and not isinstance(unit, str):
        raise TypeError(f"Unit text 'unit' must be a string or None. Got {type(unit).__name__}.")
    #
    if constraint is not None:
        if isinstance(constraint, str):
            if constraint not in ("positive", "non-negative", "non-zero"):
                raise ValueError(f"Constraint 'constraint' must be 'positive', 'non-negative', 'non-zero' or a (low, high, bounds) tuple. Got '{constraint}'.")
        elif isinstance(constraint, tuple):
            if len(constraint) != 3 or constraint[2] not in ("[]", "[)", "(]", "()"):
                raise ValueError(f"Constraint 'constraint' must be a (low, high, bounds) tuple with bounds '[]', '[)', '(]' or '()'. Got {constraint!r}.")
            elif not all(isinstance(x, numbers.Real) and not isinstance(x, bool) and np.isfinite(x) for x in constraint[:2]) or constraint[0] >= constraint[1]:
                raise ValueError(f"Constraint 'constraint' must have finite real limits with low < high. Got {constraint!r}.")
        else:
            raise TypeError(f"Constraint 'constraint' must be a string, a (low, high, bounds) tuple or None. Got {type(constraint).__name__}.")
    #
    if not isinstance(allow_none, bool):
        raise TypeError(f"None flag 'allow_none' must be a boolean. Got {type(allow_none).__name__}.")


    # ####################  COMPUTATION  ####################
    # ##########  TYPE  ##########
    if value is None and allow_none:  # Optional argument not given
        return None
    unit_text = f" ({unit})" if unit else ''  # E.g. ' (in characters)', shown in the type and constraint errors
    if not isinstance(value, numbers.Integral) or isinstance(value, bool):  # numbers.Integral also accepts NumPy integers; bool is excluded explicitly
        none_text = " or None" if allow_none else ''
        raise TypeError(f"{label} '{name}' must be an integer{unit_text}{none_text}. Got {type(value).__name__}.")


    # ##########  CONSTRAINT  ##########
    if constraint == "positive" and value <= 0:
        raise ValueError(f"{label} '{name}' must be positive{unit_text}. Got {value}.")
    elif constraint == "non-negative" and value < 0:
        raise ValueError(f"{label} '{name}' must be non-negative{unit_text}. Got {value}.")
    elif constraint == "non-zero" and value == 0:
        raise ValueError(f"{label} '{name}' must be non-zero{unit_text}. Got {value}.")
    elif isinstance(constraint, tuple):
        low, high, bounds = constraint
        above             = value >= low if bounds[0] == "[" else value > low  # '[': closed lower bound, '(': open
        below             = value <= high if bounds[1] == "]" else value < high  # ']': closed upper bound, ')': open
        if not (above and below):
            raise ValueError(f"{label} '{name}' must lie in {bounds[0]}{low:g}, {high:g}{bounds[1]}{unit_text}. Got {value}.")


    # ####################  OUTPUT  ####################
    return int(value)  # Python int (also for NumPy integers)




# ==============================
def _check_bool(
                value : object,
                name  : str,
                label : str
    ) -> bool:
    """
    Validate a boolean flag argument.

    ----------
    Parameters
    ----------
        value : object
            Argument to validate.

        name : str
            Name of the argument shown in the error messages, e.g. 'show'.

        label : str
            Role of the argument, shown in the error messages, e.g. 'Display
            flag'.

    -------
    Returns
    -------
        value : bool
            The validated flag.

    ------
    Raises
    ------
        TypeError
            If 'value' is not a boolean, or 'name' or 'label' are not
            strings.

        ValueError
            If 'name' or 'label' are empty.

    -----
    Notes
    -----
        - Every boolean flag of PANORAMA is validated with this function rather
          than with inline isinstance checks. Thus, the same argument gives the
          same error messages. NumPy booleans and the integers 0 and 1 are
          rejected.
    """

    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    for arg_name, arg_value in (("name", name), ("label", label)):
        if not isinstance(arg_value, str):
            raise TypeError(f"Error-message text '{arg_name}' must be a string. Got {type(arg_value).__name__}.")
        elif not arg_value.strip():
            raise ValueError(f"Error-message text '{arg_name}' must be a non-empty string. Got '{arg_value}'.")


    # ####################  COMPUTATION  ####################
    if not isinstance(value, bool):
        raise TypeError(f"{label} '{name}' must be a boolean. Got {type(value).__name__}.")


    # ####################  OUTPUT  ####################
    return value




# ==============================
def _check_string(
                  value       : object,
                  name        : str,
                  label       : str,
                  detail      : str = '',
                  allow_empty : bool = False,
                  allow_none  : bool = False
    ) -> str | None:
    """
    Validate a string argument (type and, optionally, non-emptiness) and return it unchanged.

    ----------
    Parameters
    ----------
        value : object
            Argument to validate.

        name : str
            Name of the argument shown in the error messages, e.g. 'catalog'
            or 'formats[0]' for an element of a container.

        label : str
            Meaning or role of the argument, shown in the error messages, e.g.
            'VizieR catalog identifier'.

        detail : str, optional
            Text appended to the expected type in the error messages, e.g.
            " (e.g. 'KC', 'KM' or 'T')". Default is '' (nothing appended).

        allow_empty : bool, optional
            If True, empty and whitespace-only strings are accepted. Default is
            False.

        allow_none : bool, optional
            If True, None is accepted and returned unchanged, as required for
            optional arguments. Default is False.

    -------
    Returns
    -------
        value : str | None
            The validated string, unchanged (not stripped), or None if it was
            None and 'allow_none' is True.

    ------
    Raises
    ------
        TypeError
            If 'value' is not a string (or None when 'allow_none' is True), or
            if 'name', 'label', 'detail', 'allow_empty' or 'allow_none' have
            the wrong type.

        ValueError
            If 'value' is empty or contains only whitespace and 'allow_empty'
            is False, or if 'name' or 'label' are empty.

    -----
    Notes
    -----
        - Every string argument of PANORAMA is validated with this function
          rather than with inline isinstance checks. Thus, the same argument
          gives the same error messages throughout the package, e.g.:
                >>> VizieR catalog identifier 'catalog' must be a string. Got int.
                >>> Block title 'title' must be a non-empty string. Got ''.

        - Restrictions on the content (a list of allowed values, a pattern or
          a date format) are checked after the call to this function, with a
          ValueError in the same message format.
    """

    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    for arg_name, arg_value in (("name", name), ("label", label)):
        if not isinstance(arg_value, str):
            raise TypeError(f"Error-message text '{arg_name}' must be a string. Got {type(arg_value).__name__}.")
        elif not arg_value.strip():
            raise ValueError(f"Error-message text '{arg_name}' must be a non-empty string. Got '{arg_value}'.")
    #
    if not isinstance(detail, str):
        raise TypeError(f"Error-message text 'detail' must be a string. Got {type(detail).__name__}.")
    #
    if not isinstance(allow_empty, bool):
        raise TypeError(f"Empty-string flag 'allow_empty' must be a boolean. Got {type(allow_empty).__name__}.")
    #
    if not isinstance(allow_none, bool):
        raise TypeError(f"None flag 'allow_none' must be a boolean. Got {type(allow_none).__name__}.")


    # ####################  COMPUTATION  ####################
    if value is None and allow_none:  # Optional argument not given
        return None
    if not isinstance(value, str):
        none_text = " or None" if allow_none else ''
        raise TypeError(f"{label} '{name}' must be a string{detail}{none_text}. Got {type(value).__name__}.")
    elif not allow_empty and not value.strip():
        raise ValueError(f"{label} '{name}' must be a non-empty string{detail}. Got '{value}'.")


    # ####################  OUTPUT  ####################
    return value




# ==============================
def _check_instance(
                    value      : object,
                    name       : str,
                    label      : str,
                    types      : type | tuple[type, ...],
                    expected   : str,
                    allow_none : bool = False
    ) -> object:
    """
    Validate that an argument is an instance of the expected class (e.g. a dictionary or a matplotlib Figure) and return it unchanged.

    ----------
    Parameters
    ----------
        value : object
            Argument to validate.

        name : str
            Name of the argument shown in the error messages, e.g. 'fig'.

        label : str
            Meaning or role of the argument, shown in the error messages, e.g.
            'Figure'.

        types : type | tuple[type, ...]
            Accepted class or classes, as in isinstance (e.g. dict, Figure).

        expected : str
            Description of the accepted classes in the error messages, e.g.
            'a matplotlib Figure' or 'a dictionary'.

        allow_none : bool, optional
            If True, None is accepted and returned unchanged, as required for
            optional arguments. Default is False.

    -------
    Returns
    -------
        value : object
            The validated argument, unchanged, or None if it was None and
            'allow_none' is True.

    ------
    Raises
    ------
        TypeError
            If 'value' is not an instance of 'types' (or None when
            'allow_none' is True), or if 'name', 'label', 'types', 'expected'
            or 'allow_none' have the wrong type.

        ValueError
            If 'name', 'label' or 'expected' are empty.

    -----
    Notes
    -----
        - Arguments that must be objects of a given class are validated with
          this function, so that they give the same error messages throughout
          the package, e.g.:
                >>> Figure 'fig' must be a matplotlib Figure. Got str.

        - The content of a container (e.g. the values of a dictionary) is
          checked after the call to this function.
    """

    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    for arg_name, arg_value in (("name", name), ("label", label), ("expected", expected)):
        if not isinstance(arg_value, str):
            raise TypeError(f"Error-message text '{arg_name}' must be a string. Got {type(arg_value).__name__}.")
        elif not arg_value.strip():
            raise ValueError(f"Error-message text '{arg_name}' must be a non-empty string. Got '{arg_value}'.")
    #
    if not (isinstance(types, type) or (isinstance(types, tuple) and len(types) > 0 and all(isinstance(t, type) for t in types))):
        raise TypeError(f"Accepted classes 'types' must be a class or a non-empty tuple of classes. Got {types!r}.")
    #
    if not isinstance(allow_none, bool):
        raise TypeError(f"None flag 'allow_none' must be a boolean. Got {type(allow_none).__name__}.")


    # ####################  COMPUTATION  ####################
    if value is None and allow_none:  # Optional argument not given
        return None
    if not isinstance(value, types):
        none_text = " or None" if allow_none else ''
        raise TypeError(f"{label} '{name}' must be {expected}{none_text}. Got {type(value).__name__}.")


    # ####################  OUTPUT  ####################
    return value




# ========================================================================
# ============================== REFRACTION ==============================
# ========================================================================

# ==============================
def _edlen_refractive_index(
                            wl_vac : int | float
    ) -> float:
    """
    Compute the refractive index of standard air at a vacuum wavelength (Edlén 1966).

    ----------
    Parameters
    ----------
        wl_vac : int | float
            Vacuum wavelength, in Angstroms. It must be positive.

    -------
    Returns
    -------
        n : float
            Refractive index of standard air (dimensionless), with
            n - 1 ≈ 3e-4 in the optical.

    ------
    Raises
    ------
        TypeError
            If 'wl_vac' is not a real number.

        ValueError
            If 'wl_vac' is not finite or not positive, or if the formula gives
            a non-finite or non-positive index. The latter occurs at the poles
            of the dispersion formula, near 1603 Å and 877 Å.

    -----
    Notes
    -----
        - The Edlén (1966) dispersion formula for standard air (15 °C,
          101325 Pa, dry, 0.03% CO2) is:
                n = 1 + 1e-8 * (8342.13 + 2406030 / (130 - s^2) + 15997 / (38.9 - s^2))
          where s = 1e4 / λ_vac is the vacuum wavenumber in μm^-1.

        - The formula is valid in the range 2000-10000 Å, and the public
          functions 'vac2air' and 'air2vac' issue a warning outside this range.
          Its poles, at s^2 = 38.9 and s^2 = 130, lie in the far UV, where
          wavelengths are conventionally quoted in vacuum.

        - Both 'vac2air' and 'air2vac' call this function, so that the two
          conversions use exactly the same index and are inverse to each
          other.

    ----------
    References
    ----------
        - Edlén, B. 1966, Metrologia, 2, 71.
    """

    # ####################  MODULES & PACKAGES  ####################
    import numpy as np


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    wl_vac = _check_real(wl_vac, "wl_vac", "Vacuum wavelength", "in Å", "positive")


    # ####################  COMPUTATION  ####################
    s2 = np.float64(1e4 / wl_vac)**2  # Squared vacuum wavenumber in μm^-2 (NumPy float: a pole gives inf, not ZeroDivisionError)
    with np.errstate(divide="ignore", invalid="ignore"):  # Poles are reported below as a ValueError
        n = 1 + (8342.13 + 2406030 / (130 - s2) + 15997 / (38.9 - s2)) / 1e8  # Refractive index of standard air, Edlén (1966)

    if not np.isfinite(n) or n <= 0:  # Only possible at or very close to the poles
        raise ValueError(f"Vacuum wavelength 'wl_vac' must give a finite and positive refractive index (it lies at a pole of the Edlén formula). Got wl_vac = {wl_vac} Å and n = {n}.")


    # ####################  OUTPUT  ####################
    return float(n)




# ===========================================================================
# ============================== ACCELERATIONS ==============================
# ===========================================================================

# ==============================
def _logg2g(
            logg  : int | float,
            name  : str,
            label : str
    ) -> float:
    """
    Convert a logarithmic surface gravity into an acceleration in cm/s^2, checking that it is finite.

    ----------
    Parameters
    ----------
        logg : int | float
            Surface gravity, log10(g / [cm s^-2]).

        name : str
            Name of the argument in the error messages (e.g. 'logg_eff').

        label : str
            Physical quantity of the argument in the error messages (e.g.
            'Effective surface gravity').

    -------
    Returns
    -------
        g : float
            Surface gravity 10**logg, in cm/s^2.

    ------
    Raises
    ------
        TypeError
            If 'logg' is not a real number, or 'name' or 'label' are not
            strings.

        ValueError
            If 'logg' is not finite, 'name' or 'label' are empty, or 10**logg
            overflows (logg ≳ 308).

    -----
    Notes
    -----
        - The functions 'loggradius2mass', 'logg_correction' and
          'eddington' call this function, so that an overflowing gravity
          always raises the same ValueError. In contrast, Python raises
          OverflowError for 10.0**400, and NumPy returns inf.
    """

    # ####################  MODULES & PACKAGES  ####################
    import numpy as np


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    logg = _check_real(logg, name, label, "log10(g / [cm s^-2])")  # Also checks 'name' and 'label'


    # ####################  COMPUTATION  ####################
    with np.errstate(over="ignore"):  # Overflow is reported below as a ValueError
        g = float(np.power(10., logg))  # Gravity in cm/s^2

    if not np.isfinite(g):
        raise ValueError(f"{label} '{name}' must give a finite gravity 10^{name}. Got {logg}.")


    # ####################  OUTPUT  ####################
    return g




# ==============================
def _electron_opacity(
                      H_frac : int | float
    ) -> float:
    """
    Compute the electron-scattering (Thomson) opacity of a fully ionized H/He plasma.

    ----------
    Parameters
    ----------
        H_frac : int | float
            Hydrogen mass fraction X, in [0, 1].

    -------
    Returns
    -------
        kappa_e : float
            Electron-scattering opacity κ_e, in cm^2/g.

    ------
    Raises
    ------
        TypeError
            If 'H_frac' is not a real number.

        ValueError
            If 'H_frac' is not finite or is outside [0, 1].

    -----
    Notes
    -----
        - The opacity per unit mass of a fully ionized H/He plasma, with
          metals neglected, is:
                κ_e = σ_T / (μ_e * m_u) = σ_T / (2 * m_u) * (1 + X) ≈ 0.2003 * (1 + X) cm^2/g
          where σ_T is the Thomson cross-section, m_u is the atomic mass unit
          and μ_e = 2 / (1 + X) is the mean molecular weight per free electron.
          σ_T and m_u are taken from astropy.constants. The opacity is ≈ 0.34
          cm^2/g for X = 0.7 and 0.40 cm^2/g for pure hydrogen.

        - The rounded value 0.20 * (1 + X), often quoted in the literature, is
          0.16 % smaller.

        - The functions 'logg_correction' and 'eddington' use this
          opacity, through '_radiative_acceleration' and, in 'eddington', also
          directly for L_edd. Thus, both functions always use the same value.
    """

    # ####################  MODULES & PACKAGES  ####################
    from astropy import constants as cte
    from astropy import units as u


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    H_frac = _check_real(H_frac, "H_frac", "Hydrogen mass fraction", "dimensionless", (0., 1., "[]"))


    # ####################  COMPUTATION  ####################
    kappa_e = (cte.sigma_T / (2 * cte.u)).to(u.cm**2 / u.g).value * (1 + H_frac)  # κ_e = σ_T / (2 m_u) * (1 + X) ≈ 0.2003 * (1 + X) cm^2/g


    # ####################  OUTPUT  ####################
    return float(kappa_e)




# ==============================
def _radiative_acceleration(
                            teff   : int | float,
                            H_frac : int | float
    ) -> float:
    """
    Compute the radiative acceleration on free electrons at the stellar surface.

    ----------
    Parameters
    ----------
        teff : int | float
            Effective temperature in Kelvin (K). It must be positive.

        H_frac : int | float
            Hydrogen mass fraction X, in [0, 1].

    -------
    Returns
    -------
        g_rad : float
            Radiative acceleration on free electrons κ_e * σ * Teff^4 / c, in
            cm/s^2.

    ------
    Raises
    ------
        TypeError
            If any input is not a real number.

        ValueError
            If any input is not finite, 'teff' is not positive, 'H_frac' is
            outside [0, 1], or the computed acceleration is not finite.

    -----
    Notes
    -----
        - The radiative flux at the surface is F = σ * Teff^4, and the
          radiative acceleration on matter with opacity κ_e is:
                g_rad = κ_e * F / c = κ_e * σ * Teff^4 / c
          where κ_e is given by '_electron_opacity' and c is the speed of
          light. The acceleration depends only on Teff and X, not on the mass
          or the radius.

        - g_rad is a lower limit to the total radiative acceleration because
          line and bound-free opacities are neglected.

        - The functions 'logg_correction' and 'eddington' call this
          function, so that both always give the same g_rad.
    """

    # ####################  MODULES & PACKAGES  ####################
    from astropy import constants as cte
    from astropy import units as u
    import numpy as np


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    teff = _check_real(teff, "teff", "Effective temperature", "in K", "positive")
    #
    H_frac = _check_real(H_frac, "H_frac", "Hydrogen mass fraction", "dimensionless", (0., 1., "[]"))


    # ####################  COMPUTATION  ####################
    kappa_e = _electron_opacity(H_frac) * (u.cm**2 / u.g)
    with np.errstate(over="ignore", invalid="ignore"):  # Overflow is reported below as a ValueError
        g_rad = float((kappa_e * cte.sigma_sb * (teff * u.K)**4 / cte.c).to(u.cm / u.s**2).value)  # g_rad = κ_e * σ * Teff^4 / c

    if not np.isfinite(g_rad):
        raise ValueError(f"Effective temperature 'teff' must give a finite radiative acceleration. Got {teff} K.")


    # ####################  OUTPUT  ####################
    return g_rad




# ==============================
def _centrifugal_acceleration(
                              vsini  : int | float,
                              radius : int | float
    ) -> float:
    """
    Compute the centrifugal acceleration at the stellar equator estimated from the projected rotational velocity.

    ----------
    Parameters
    ----------
        vsini : int | float
            Projected rotational velocity in km/s. It must be non-negative.

        radius : int | float
            Stellar radius in solar radii. It must be positive.

    -------
    Returns
    -------
        g_cen : float
            Centrifugal acceleration (v sin i)^2 / R, in cm/s^2. It is 0 if
            vsini = 0.

    ------
    Raises
    ------
        TypeError
            If any input is not a real number.

        ValueError
            If any input is not finite, 'vsini' is negative, 'radius' is not
            positive, or the computed acceleration is not finite.

    -----
    Notes
    -----
        - The centrifugal acceleration at the equator of a sphere of radius R
          rotating with equatorial velocity v_eq is v_eq^2 / R. Since
          v sin i <= v_eq, (v sin i)^2 / R is a lower limit to this
          acceleration (Herrero et al. 1992; Repolust et al. 2004).

        - The functions 'logg_correction' and 'eddington' call this
          function, so that both always give the same g_cen.

    ----------
    References
    ----------
        - Herrero, A., Kudritzki, R. P., Vílchez, J. M. et al. 1992,
          A&A, 261, 209.
        - Repolust, T., Puls, J. & Herrero, A. 2004, A&A, 415, 349.
    """

    # ####################  MODULES & PACKAGES  ####################
    from astropy import units as u
    import numpy as np


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    vsini = _check_real(vsini, "vsini", "Projected rotational velocity", "in km/s", "non-negative")
    #
    radius = _check_real(radius, "radius", "Stellar radius", "in R☉", "positive")


    # ####################  COMPUTATION  ####################
    with np.errstate(over="ignore", invalid="ignore"):  # Overflow is reported below as a ValueError
        g_cen = float(((vsini * u.km / u.s)**2 / (radius * u.Rsun)).to(u.cm / u.s**2).value)  # g_cen = (v sin i)^2 / R

    if not np.isfinite(g_cen):
        raise ValueError(f"Projected rotational velocity 'vsini' and stellar radius 'radius' must give a finite centrifugal acceleration. Got vsini = {vsini} km/s and radius = {radius} R☉.")


    # ####################  OUTPUT  ####################
    return g_cen
