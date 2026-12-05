"""
Internal helpers of the 'tex' module. They validate the file arguments shared
by the public functions, and the modules 'spec', 'obs' and 'prismas' reuse
these checks. They also read and normalize the lists of object names used by
the catalog queries ('queryviz', 'querysimbad'). The module 'prismas' reuses
this reader for its model catalogs. Finally, the helpers read the fields of the
SIMBAD results.

Conventions shared by every function in this module:
    - Functions are private (leading underscore) and are not exposed at the
      package level. They are used by the public functions of 'panorama.tex'.
      The readers of the .aux and .bib files are shared by 'nobib',
      'missingbib' and 'dupbib'.
      In addition, every module of PANORAMA uses the path and file helpers
      '_check_path', '_check_input_file' and '_check_output_file'.
    - File arguments are paths that include the filename. They are given either
      as strings or as pathlib.Path objects and are returned as pathlib.Path
      objects. Output directories are never created.
    - All functions validate their inputs before any computation.
"""

from __future__ import annotations

# ===================================================================
# ============================== FILES ==============================
# ===================================================================

# ==============================
def _check_path(
                value      : object,
                name       : str,
                label      : str,
                detail     : str = '',
                allow_none : bool = False
    ) -> Path | None:
    """
    Validate that an argument is a path (str or os.PathLike) and convert it to a Path.

    ----------
    Parameters
    ----------
        value : object
            Argument to check.

        name : str
            Name of the argument in the error messages (e.g. 'folder').

        label : str
            Role of the argument in the error messages (e.g. 'Data
            directory').

        detail : str, optional
            Text appended to 'a path (str or pathlib.Path)' in the message of
            the type error (e.g. ' to a directory', ' to the .bib file').
            Default is ''.

        allow_none : bool, optional
            If True, None is accepted and returned unchanged.
            Default is False.

    -------
    Returns
    -------
        path : Path | None
            The argument as a Path, or None if the argument is None and
            'allow_none' is True.

    ------
    Raises
    ------
        TypeError
            If 'value' is not a str or os.PathLike (nor None when 'allow_none'
            is True), or if 'name', 'label', 'detail' or 'allow_none' have the
            wrong type.

        ValueError
            If 'name' or 'label' are empty.

    -----
    Notes
    -----
        - Every path argument of PANORAMA is checked with this function, never
          with inline isinstance checks. The function does not check whether
          the path exists, whether it is a file or a directory, or its
          permissions. Instead, '_check_input_file' and '_check_output_file'
          call this function and add the existence and permission checks of
          files.
    """

    # ####################  MODULES & PACKAGES  ####################
    import os
    from pathlib import Path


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
    if not isinstance(allow_none, bool):
        raise TypeError(f"None flag 'allow_none' must be a boolean. Got {type(allow_none).__name__}.")


    # ####################  COMPUTATION  ####################
    if value is None and allow_none:  # Optional argument not given
        return None
    if not isinstance(value, (str, os.PathLike)):
        none_text = " or None" if allow_none else ''
        raise TypeError(f"{label} '{name}' must be a path (str or pathlib.Path){detail}{none_text}. Got {type(value).__name__}.")


    # ####################  OUTPUT  ####################
    return Path(value)




# ==============================
def _check_input_file(
                      file  : str | Path,
                      name  : str,
                      label : str,
                      kind  : str
    ) -> Path:
    """
    Validate an input file argument (path, existence, type and read permission) and convert it to a Path.

    ----------
    Parameters
    ----------
        file : str | Path
            Path and filename of the input file.

        name : str
            Name of the argument in the error messages (e.g. 'aux_file').

        label : str
            Role of the argument in the error messages (e.g. 'LaTeX auxiliary
            file').

        kind : str
            Kind of file in the error messages (e.g. '.aux file', 'pickle
            file').

    -------
    Returns
    -------
        file : Path
            The input file as a Path.

    ------
    Raises
    ------
        TypeError
            If 'file' is not a path, or if 'name', 'label' or 'kind' are not
            strings.

        ValueError
            If 'name', 'label' or 'kind' are empty.

        FileNotFoundError
            If the file does not exist.

        IsADirectoryError
            If the path points to a directory.

        PermissionError
            If the file cannot be read.

    -----
    Notes
    -----
        - This function is shared by 'nobib', 'missingbib', 'dupbib',
          'read_pkl', 'panorama.spec.readspec' and
          'panorama.prismas.needed_models', and by the catalog reader and the
          SPAMMS runner of 'prismas' ('_read_catalog' and '_run_spamms').
          Therefore, the same argument gives the same error messages in all
          these functions.
    """

    # ####################  MODULES & PACKAGES  ####################
    import os
    from pathlib import Path


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    for arg_name, arg_value in (("name", name), ("label", label), ("kind", kind)):
        if not isinstance(arg_value, str):
            raise TypeError(f"Error-message text '{arg_name}' must be a string. Got {type(arg_value).__name__}.")
        elif not arg_value.strip():
            raise ValueError(f"Error-message text '{arg_name}' must be a non-empty string. Got '{arg_value}'.")
    #
    file = _check_path(file, name, label, f" to the {kind}")
    if not file.exists():
        raise FileNotFoundError(f"{label} not found: '{file}'.")
    elif not file.is_file():
        raise IsADirectoryError(f"Expected a {kind} but found a directory: '{file}'.")
    elif not os.access(file, os.R_OK):
        raise PermissionError(f"Permission denied to read {kind}: '{file}'.")


    # ####################  OUTPUT  ####################
    return file




# ==============================
def _check_output_file(
                       output_file : str | Path | None,
                       allow_none  : bool = False,
                       name        : str = "output_file",
                       label       : str = "Output file"
    ) -> Path | None:
    """
    Validate an output file argument (path, existing parent directory) and convert it to a Path.

    ----------
    Parameters
    ----------
        output_file : str | Path | None
            Path and filename of the output file, or None if 'allow_none' is
            True.

        allow_none : bool, optional
            If True, None is accepted and returned unchanged. In that case,
            nothing is written. Default is False.

        name : str, optional
            Name of the argument in the error messages (e.g. 'filename').
            Default is 'output_file'.

        label : str, optional
            Role of the argument in the error messages (e.g. 'Base
            filename'). Default is 'Output file'.

    -------
    Returns
    -------
        output_file : Path | None
            The output file as a Path, or None.

    ------
    Raises
    ------
        TypeError
            If 'output_file' is not a path (nor None when 'allow_none' is
            True), if 'allow_none' is not a boolean, or if 'name' or 'label'
            are not strings.

        ValueError
            If 'name' or 'label' are empty.

        IsADirectoryError
            If 'output_file' is an existing directory.

        FileNotFoundError
            If the directory of 'output_file' does not exist.

        NotADirectoryError
            If the parent of 'output_file' exists but is not a directory.

    -----
    Notes
    -----
        - This function is shared by 'queryviz', 'querysimbad', 'savefig_pkl',
          'panorama.spec.writespec', 'rmvspec', 'normspec',
          'panorama.obs.fits_catalog', 'panorama.prismas.find_models' and
          'needed_models'. Therefore, the same argument gives the same error
          messages in all these functions. Output directories are never
          created.

        - 'name' and 'label' identify arguments with another name or role,
          e.g. the base filename 'filename' of 'savefig_pkl'.
    """

    # ####################  MODULES & PACKAGES  ####################
    from pathlib import Path


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    if not isinstance(allow_none, bool):
        raise TypeError(f"None flag 'allow_none' must be a boolean. Got {type(allow_none).__name__}.")
    #
    for arg_name, arg_value in (("name", name), ("label", label)):
        if not isinstance(arg_value, str):
            raise TypeError(f"Error-message text '{arg_name}' must be a string. Got {type(arg_value).__name__}.")
        elif not arg_value.strip():
            raise ValueError(f"Error-message text '{arg_name}' must be a non-empty string. Got '{arg_value}'.")
    #
    if output_file is None and allow_none:
        return None
    output_file = _check_path(output_file, name, label)
    if output_file.is_dir():
        raise IsADirectoryError(f"{label} '{name}' is an existing directory, not a file: '{output_file}'.")
    elif not output_file.parent.exists():
        raise FileNotFoundError(f"Output directory does not exist: '{output_file.parent}'.")
    elif not output_file.parent.is_dir():
        raise NotADirectoryError(f"Output directory is not a directory: '{output_file.parent}'.")


    # ####################  OUTPUT  ####################
    return output_file




# =================================================================
# ============================== BIB ==============================
# =================================================================

# ==============================
def _read_cited_keys(
                     aux_file : str | Path
    ) -> set[str]:
    """
    Read the citation keys of a LaTeX .aux file, in both the BibTeX and the biblatex formats.

    ----------
    Parameters
    ----------
        aux_file : str | Path
            Path and filename of the LaTeX .aux file produced during
            compilation.

    -------
    Returns
    -------
        cited_keys : set[str]
            Set of the cited keys. A key cited several times appears once. The
            wildcard '*' of \\nocite{*} is kept, so that the caller decides how
            to treat it.

    ------
    Raises
    ------
        TypeError
            If 'aux_file' is not a string or a pathlib.Path.

        FileNotFoundError
            If the file does not exist.

        IsADirectoryError
            If the path points to a directory.

        PermissionError
            If the file cannot be read.

    -----
    Notes
    -----
        - The function reads the BibTeX (\\citation{...}) and the biblatex
          (\\abx@aux@cite{...}, with or without the refsection argument)
          citation commands. A command with several keys, e.g. the
          \\citation{a,b} produced by \\cite{a,b}, gives one key per name.

        - The file is read as UTF-8. Characters that are not valid UTF-8
          (e.g. in a latin-1 file) are replaced, because only the ASCII
          citation keys are read.

        - This function is shared by 'nobib' and 'missingbib', so that both
          read the citations in the same way.
    """

    # ####################  MODULES & PACKAGES  ####################
    import re


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    aux_file = _check_input_file(aux_file, "aux_file", "LaTeX auxiliary file", ".aux file")


    # ####################  COMPUTATION  ####################
    # ##########  READ  ##########
    with open(aux_file, "r", encoding="utf-8", errors="replace") as f:  # Non-UTF-8 characters (e.g. latin-1) cannot occur in the keys
        aux_content = f.read()  # Whole file as a single string


    # ##########  EXTRACT CITATIONS  ##########
    cited_keys = set()  # A set: a key cited several times is counted once

    for match in re.findall(r"\\citation{([^}]+)}", aux_content):  # Standard BibTeX citations
        cited_keys.update(k.strip() for k in match.split(","))  # \cite{a,b} produces a single \citation{a,b}

    for match in re.findall(r"\\abx@aux@cite(?:{[^}]*})?{([^}]+)}", aux_content):  # Citations of biblatex (with or without the refsection argument)
        cited_keys.update(k.strip() for k in match.split(","))


    # ####################  OUTPUT  ####################
    return cited_keys




# ==============================
def _read_bib_entries(
                      bib_file : str | Path
    ) -> list[tuple[str, str]]:
    """
    Read the bibliography entries of a .bib file and return the citation key and the text of each one.

    ----------
    Parameters
    ----------
        bib_file : str | Path
            Path and filename of the bibliography .bib file.

    -------
    Returns
    -------
        entries : list[tuple[str, str]]
            List of the bibliography entries, in the order of the file. Each
            element is a tuple (key, text), where 'key' is the citation key and
            'text' is the whole entry, from '@type{' (or '@type(') to the
            start of the next block. Keys defined several times appear once
            per definition.

    ------
    Raises
    ------
        TypeError
            If 'bib_file' is not a string or a pathlib.Path.

        FileNotFoundError
            If the file does not exist.

        IsADirectoryError
            If the path points to a directory.

        PermissionError
            If the file cannot be read.

    -----
    Notes
    -----
        - The file is split at every '@type{' or '@type(' block, the two
          delimiters accepted by BibTeX. The @string, @comment and @preamble
          blocks, and any text between entries, are skipped because they are
          not bibliography entries.

        - The file is read as UTF-8. Characters that are not valid UTF-8
          (e.g. accented letters of a latin-1 file) are replaced, because only
          the ASCII keys and DOIs are read.

        - This function is shared by 'nobib', 'missingbib' and 'dupbib', so
          that the three functions recognize the same entries and keys.
    """

    # ####################  MODULES & PACKAGES  ####################
    import re


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    bib_file = _check_input_file(bib_file, "bib_file", "Bibliography file", ".bib file")


    # ####################  COMPUTATION  ####################
    # ##########  READ  ##########
    with open(bib_file, "r", encoding="utf-8", errors="replace") as f:  # Non-UTF-8 characters (e.g. latin-1 titles) do not affect keys and DOIs
        bib_content = f.read()


    # ##########  SPLIT ENTRIES  ##########
    entries = []
    for block in re.split(r"(?=@\w+\s*[{(])", bib_content):  # One block per '@type{' or '@type('
        key_match = re.match(r"@(?!string\b|comment\b|preamble\b)\w+\s*[{(]\s*([^,\s]+)\s*,", block, flags=re.IGNORECASE)
        if key_match is not None:  # Not a bibliography entry otherwise (@string, @comment, text between entries...)
            entries.append((key_match.group(1), block))


    # ####################  OUTPUT  ####################
    return entries




# =====================================================================
# ============================== OBJECTS ==============================
# =====================================================================

# ==============================
def _read_object_names(
                       input_file : str | Path | list[str]
    ) -> list[str]:
    """
    Validate a list of object names, or read it from a text file, following the PANORAMA convention for object lists.

    ----------
    Parameters
    ----------
        input_file : str | Path | list[str]
            Either a non-empty list of object names or the path and filename of
            a text file (e.g. txt, dat, ascii) that contains the object names
            in its first column.

    -------
    Returns
    -------
        object_names : list[str]
            Object names in the input order, as given by the user and without
            normalization (see '_normalize_name').

    ------
    Raises
    ------
        TypeError
            If 'input_file' is neither a list nor a path, or if the list
            contains non-string elements.

        FileNotFoundError
            If 'input_file' is a path that does not exist.

        IsADirectoryError
            If 'input_file' is an existing directory.

        PermissionError
            If 'input_file' is a file that cannot be read.

        ValueError
            If the list is empty or contains empty names, or if the file
            contains no object names.

    -----
    Notes
    -----
        - In an input file, lines starting with '#' and empty lines are
          ignored. Only the first whitespace-separated column is read.
          Therefore, names that contain spaces must be written with underscores
          (e.g. 'HD_91316').

        - A list given by the user is returned as a new list, so that the input
          is not modified.
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PYTHON #####
    import os


    # ##### PANORAMA #####
    from ..units.units_support import _check_string


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    if isinstance(input_file, (str, os.PathLike)):  # Branch on the accepted type: path or list
        input_file = _check_input_file(input_file, "input_file", "Object list file", "file of object names")
    elif isinstance(input_file, list):
        if len(input_file) == 0:
            raise ValueError("Object list 'input_file' must contain at least one object name. Got an empty list.")
        for i, name in enumerate(input_file):
            _check_string(name, f"input_file[{i}]", "Object name")
    else:
        raise TypeError(f"Object list 'input_file' must be either a list of object names or a path (str or pathlib.Path) to a file containing object names. Got {type(input_file).__name__}.")


    # ####################  COMPUTATION  ####################
    # ##########  OPTION 1: LIST OF OBJECT NAMES  ##########
    if isinstance(input_file, list):
        object_names = list(input_file)


    # ##########  OPTION 2: FILE PATH  ##########
    else:
        object_names = []
        with open(input_file, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):  # Skip empty lines and comments
                    continue
                object_names.append(line.split()[0])  # First column only
        #
        if len(object_names) == 0:
            raise ValueError(f"Object list 'input_file' must contain at least one object name. Got none in '{input_file}'.")


    # ####################  OUTPUT  ####################
    return object_names




# ==============================
def _normalize_name(
                    name : str
    ) -> str:
    """
    Normalize an object name before querying a catalog (SIMBAD or the Sesame name resolver).

    ----------
    Parameters
    ----------
        name : str
            Object name as given by the user (e.g. 'HD_91316', 'BD+60_2522').

    -------
    Returns
    -------
        norm_name : str
            Name in which underscores are replaced by spaces, repeated
            whitespace is collapsed and surrounding whitespace is removed (e.g.
            'HD 91316', 'BD+60 2522').

    ------
    Raises
    ------
        TypeError
            If 'name' is not a string.

        ValueError
            If 'name' is empty.

    -----
    Notes
    -----
        - In the PANORAMA object lists, underscores stand for spaces.
          Therefore, they are replaced by spaces rather than removed. Their
          removal would merge the words of multi-word names, and SIMBAD does
          not resolve the merged name ('Cyg_OB2_12' -> 'CygOB212').
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PYTHON #####
    import re


    # ##### PANORAMA #####
    from ..units.units_support import _check_string


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    name = _check_string(name, "name", "Object name")


    # ####################  COMPUTATION  ####################
    norm_name = name.replace("_", " ")  # Underscores stand for spaces ('HD_91316' → 'HD 91316')
    norm_name = re.sub(r"\s+", " ", norm_name)  # Collapse repeated whitespace


    # ####################  OUTPUT  ####################
    return norm_name.strip()




# ===================================================================
# ============================== QUERY ==============================
# ===================================================================

# ==============================
def _get_simbad_field(
                      row        : Row,
                      field      : str,
                      candidates : dict[str, tuple[str, ...]]
    ) -> object:
    """
    Read a field of a SIMBAD result row, trying the column names of the TAP-based and of the legacy astroquery APIs.

    ----------
    Parameters
    ----------
        row : Row
            astropy.table.Row returned by Simbad.query_object.

        field : str
            Key of 'candidates' (e.g. 'ra', 'sp_type').

        candidates : dict[str, tuple[str, ...]]
            A dictionary keyed by field; each value is the tuple of column
            names to try, in order (TAP name first, legacy name second).

    -------
    Returns
    -------
        value : object
            Value of the first candidate column present in the row, with bytes
            decoded to str. The value is None if no candidate column is present
            or if the value is masked.

    ------
    Raises
    ------
        TypeError
            If 'row' is not an astropy.table.Row, if 'field' is not a string,
            or if 'candidates' is not a dictionary of tuples of strings.

        ValueError
            If 'field' is not a key of 'candidates'.

    -----
    Notes
    -----
        - This function is used by 'panorama.tex.querysimbad' to support both
          astroquery >= 0.4.8 (TAP service, lowercase field names) and older
          versions (uppercase legacy names).
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PYTHON #####
    from astropy.table import Row
    import numpy as np


    # ##### PANORAMA #####
    from ..units.units_support import _check_instance, _check_string


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    row = _check_instance(row, "row", "SIMBAD result row", Row, "an astropy.table.Row")
    #
    candidates = _check_instance(candidates, "candidates", "SIMBAD column lookup", dict, "a dictionary of tuples of column names")
    for key, names in candidates.items():
        if not isinstance(names, tuple) or not all(isinstance(n, str) for n in names):
            raise TypeError(f"SIMBAD column lookup 'candidates' must map each field to a tuple of column names (strings). Got {names!r} for '{key}'.")
    #
    field = _check_string(field, "field", "SIMBAD field", allow_empty=True)  # Unknown fields, including '', are rejected below
    if field not in candidates:
        raise ValueError(f"SIMBAD field 'field' must be a key of 'candidates' ({', '.join(candidates)}). Got '{field}'.")


    # ####################  COMPUTATION  ####################
    for col in candidates[field]:  # TAP name first, legacy name second
        if col in row.colnames:
            value = row[col]
            if np.ma.is_masked(value):  # Masked cell: SIMBAD has no value for this object
                return None
            return value.decode() if isinstance(value, bytes) else value  # Some astroquery / astropy versions return string columns as bytes


    # ####################  OUTPUT  ####################
    return None  # None of the candidate columns is in the table




# ==============================
def _to_float(
              x : object
    ) -> float:
    """
    Convert a value read from a catalog to float, returning NaN when it cannot be converted.

    ----------
    Parameters
    ----------
        x : object
            Value to convert (number, numeric string or None).

    -------
    Returns
    -------
        value : float
            float(x), or NaN if 'x' is None or cannot be converted.

    -----
    Notes
    -----
        - Any object is a valid input, because missing catalog values arrive as
          None. Therefore, the argument is not validated. A conversion failure
          is the expected signal of missing data.
    """

    # ####################  MODULES & PACKAGES  ####################
    import numpy as np


    # ####################  COMPUTATION  ####################
    try:
        value = float(x)
    except (TypeError, ValueError):  # None, empty or non-numeric strings
        value = np.nan


    # ####################  OUTPUT  ####################
    return value
