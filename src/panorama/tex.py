"""
Manuscript, catalog and figure utilities for the final stages of the
spectroscopic analysis of (massive) stars.

Conventions shared by every function in this module:
    - File arguments are paths that include the filename. They are given either
      as strings or as pathlib.Path objects.
    - Bibliography checks support both BibTeX and biblatex documents.
    - Figures are saved with the PANORAMA conventions. Each figure is also
      stored as a pickle file, so that it can be edited later.
    - Catalog queries (VizieR, SIMBAD) require internet access.
    - All functions validate their inputs before any computation.
"""

from __future__ import annotations

# =================================================================
# ============================== BIB ==============================
# =================================================================

# ==============================
def nobib(
          aux_file : str | Path,
          bib_file : str | Path
    ) -> list[str]:
    """
    Identify the bibliography entries of a .bib file that are not cited in a LaTeX .aux file.

    ----------
    Parameters
    ----------
        aux_file : str | Path
            Path and filename of the LaTeX .aux file produced during
            compilation.

        bib_file : str | Path
            Path and filename of the bibliography .bib file.

    -------
    Returns
    -------
        unused_keys : list[str]
            List of the keys that are defined in the .bib file but never cited
            in the .aux file, in alphabetical order.

    ------
    Raises
    ------
        TypeError
            If any input is not a string or a pathlib.Path.

        FileNotFoundError
            If any file does not exist.

        IsADirectoryError
            If any path points to a directory.

        PermissionError
            If any file cannot be read.

    -----
    Notes
    -----
        - The function supports both the BibTeX (\\citation{...}) and the
          biblatex (\\abx@aux@cite{...}) citation formats.

        - The function ignores the @string, @comment and @preamble blocks of
          the .bib file, because they are not bibliography entries.

        - If the document uses \\nocite{*}, every entry is formally cited. In
          that case, the function issues a warning and excludes the wildcard
          from the comparison.

        - The function must be run after a full compilation (LaTeX +
          BibTeX/Biber + LaTeX), so that the .aux file contains every citation.
          A typical application is the cleaning of a .bib file exported from
          ADS before a paper is submitted.

        - The opposite check, which identifies cited but undefined keys, is
          performed by 'missingbib'. Duplicated entries are identified by
          'dupbib'.
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PYTHON #####
    import warnings


    # ##### PANORAMA #####
    from .support.package.package_style import _PanoramaUserWarning
    from .support.tex.tex_support import _check_input_file, _read_bib_entries, _read_cited_keys


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    aux_file = _check_input_file(aux_file, "aux_file", "LaTeX auxiliary file", ".aux file")
    #
    bib_file = _check_input_file(bib_file, "bib_file", "Bibliography file", ".bib file")


    # ####################  COMPUTATION  ####################
    # ##########  AUX FILE  ##########
    # ##### EXTRACT CITATIONS #####
    cited_keys = _read_cited_keys(aux_file)  # BibTeX and biblatex citations, including the \nocite{*} wildcard


    # ##### CHECKS #####
    if "*" in cited_keys:  # \nocite{*} cites the whole .bib file
        warnings.warn(
                      "The document uses \\nocite{*}: every .bib entry is formally cited. "
                      "The wildcard is ignored and only explicit citations are compared.",
                      _PanoramaUserWarning,
                      stacklevel=2  # Point the warning to the caller
                     )
        cited_keys.discard("*")  # The wildcard is not a key


    # ##########  BIB FILE  ##########
    # ##### EXTRACT KEYS #####
    bib_keys = {key for key, _ in _read_bib_entries(bib_file)}  # Entry keys ('@type{key,'), skipping non-entry blocks


    # ####################  OUTPUT  ####################
    unused_keys = sorted(bib_keys - cited_keys)  # Defined in the .bib file but never cited
    return unused_keys




# ==============================
def missingbib(
               aux_file : str | Path,
               bib_file : str | Path
    ) -> list[str]:
    """
    Identify the citation keys of a LaTeX .aux file that are not defined in a .bib file.

    ----------
    Parameters
    ----------
        aux_file : str | Path
            Path and filename of the LaTeX .aux file produced during
            compilation.

        bib_file : str | Path
            Path and filename of the bibliography .bib file.

    -------
    Returns
    -------
        missing_keys : list[str]
            List of the keys that are cited in the document but not defined in
            the .bib file, in alphabetical order.

    ------
    Raises
    ------
        TypeError
            If any input is not a string or a pathlib.Path.

        FileNotFoundError
            If any file does not exist.

        IsADirectoryError
            If any path points to a directory.

        PermissionError
            If any file cannot be read.

    -----
    Notes
    -----
        - This function performs the check complementary to that of 'nobib'.
          Missing keys produce "Citation undefined" warnings and "?" marks in
          the compiled PDF.

        - The function supports both the BibTeX (\\citation{...}) and the
          biblatex (\\abx@aux@cite{...}) citation formats. It ignores the
          \\nocite{*} wildcard.

        - BibTeX keys are compared case-sensitively, as LaTeX does when it
          resolves citations.
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PANORAMA #####
    from .support.tex.tex_support import _check_input_file, _read_bib_entries, _read_cited_keys


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    aux_file = _check_input_file(aux_file, "aux_file", "LaTeX auxiliary file", ".aux file")
    #
    bib_file = _check_input_file(bib_file, "bib_file", "Bibliography file", ".bib file")


    # ####################  COMPUTATION  ####################
    # ##########  AUX FILE  ##########
    # ##### EXTRACT CITATIONS #####
    cited_keys = _read_cited_keys(aux_file)  # BibTeX and biblatex citations
    cited_keys.discard("*")  # \nocite{*} wildcard is not a key


    # ##########  BIB FILE  ##########
    # ##### EXTRACT KEYS #####
    bib_keys = {key for key, _ in _read_bib_entries(bib_file)}  # Entry keys, skipping non-entry blocks


    # ####################  OUTPUT  ####################
    missing_keys = sorted(cited_keys - bib_keys)  # Cited in the document but not defined in the .bib file
    return missing_keys




# ==============================
def dupbib(
           bib_file : str | Path
    ) -> dict[str, dict]:
    """
    Find duplicated entries in a .bib file, either by citation key or by DOI.

    ----------
    Parameters
    ----------
        bib_file : str | Path
            Path and filename of the bibliography .bib file.

    -------
    Returns
    -------
        results_dict : dict[str, dict]
            A dictionary containing the following key-value pairs:
                - 'keys' : dict[str, int]
                    A dictionary keyed by citation key (defined more than
                    once); each value is its number of occurrences. Keys that
                    differ only in case are grouped, because BibTeX treats them
                    as the same key. The first spelling found is reported. The
                    dictionary is empty if there are no duplicated keys.

                - 'dois' : dict[str, list[str]]
                    A dictionary keyed by normalized DOI (shared by more than
                    one entry); each value is the list of citation keys that
                    point to it. These keys therefore refer to the same paper,
                    cited under different keys. The dictionary is empty if
                    there are no duplicated DOIs.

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
        - Duplicated keys cause BibTeX to stop with "Repeated entry" errors,
          whereas biblatex silently keeps only the first entry.

        - Duplicated DOIs are common when .bib files from different projects
          are merged. For example, the same paper can be exported from ADS as
          "2014A&A...564A..52L" and stored by hand as "Langer2014". Duplicated
          DOIs do not break the compilation, but they produce duplicated
          references.

        - This function compares keys case-insensitively, whereas 'nobib' and
          'missingbib' compare them case-sensitively, as LaTeX does when it
          resolves citations. Therefore, 'Sana2012' and 'sana2012' are a
          duplicated key for 'dupbib' but two different keys for 'nobib' and
          'missingbib'.

        - DOIs are compared case-insensitively after the removal of any
          "http://doi.org/", "https://doi.org/", "http://dx.doi.org/" or
          "https://dx.doi.org/" prefix.
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PYTHON #####
    from collections import Counter
    import re


    # ##### PANORAMA #####
    from .support.tex.tex_support import _check_input_file, _read_bib_entries


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    bib_file = _check_input_file(bib_file, "bib_file", "Bibliography file", ".bib file")


    # ##########  DICTIONARY  ##########
    results_dict = {
                    'keys' : {},
                    'dois' : {},
                   }


    # ####################  COMPUTATION  ####################
    # ##########  BIB FILE  ##########
    # ##### EXTRACT KEYS & DOIS #####
    keys    = []
    doi_map = {}

    for key, entry in _read_bib_entries(bib_file):  # Bibliography entries only (@string, @comment... skipped)
        keys.append(key)  # Every occurrence is kept, so that duplicates can be counted

        doi_match = re.search(r"\bdoi\s*=\s*[{\"]\s*([^}\"]+?)\s*[}\"]", entry, flags=re.IGNORECASE)  # doi = {...} or doi = "..."
        if doi_match is not None:
            doi = re.sub(r"^https?://(dx\.)?doi\.org/", '', doi_match.group(1).strip(), flags=re.IGNORECASE).lower()  # Normalized DOI
            doi_map.setdefault(doi, []).append(key)  # Normalized DOI -> keys of the entries that share it


    # ##########  DUPLICATES  ##########
    # ##### KEYS #####
    key_counts     = Counter(k.lower() for k in keys)  # BibTeX keys are case-insensitive for duplicates
    first_spelling = {}
    for k in keys:
        first_spelling.setdefault(k.lower(), k)  # Report the first spelling found
    dup_keys = {first_spelling[k]: n for k, n in key_counts.items() if n > 1}


    # ##### DOIS #####
    dup_dois = {doi: ks for doi, ks in doi_map.items() if len(ks) > 1}  # DOIs shared by more than one entry


    # ####################  OUTPUT  ####################
    results_dict.update({
                         'keys' : dup_keys,
                         'dois' : dup_dois,
                        })
    return results_dict




# ===================================================================
# ============================== QUERY ==============================
# ===================================================================

# ==============================
def queryviz(
             input_file  : str | Path | list[str],
             catalog     : str,
             output_file : str | Path = "vizier_output.txt",
             col_width   : int = 15
    ) -> None:
    """
    Query a VizieR catalog for a list of objects and save the results as a fixed-width text table.

    ----------
    Parameters
    ----------
        input_file : str | Path | list[str]
            Either a non-empty list of object names or the path and filename of
            a text file (e.g. txt, dat, ascii) that contains the object names
            in its first column.

        catalog : str
            VizieR catalog identifier (e.g. 'I/239/hip_main' for Hipparcos,
            'I/355/gaiadr3' for Gaia DR3, 'B/mk/mktypes' for MK spectral
            types).

        output_file : str | Path, optional
            Path and filename of the output file.
            Default is "vizier_output.txt".

        col_width : int, optional
            Fixed width of each column of the output file, in characters. The
            width must be positive. Default is 15.

    -------
    Returns
    -------
        None
            The results are written to 'output_file'.

    ------
    Raises
    ------
        TypeError
            If any input has the wrong type.

        FileNotFoundError
            If 'input_file' is a path that does not exist, or the directory
            of 'output_file' does not exist.

        IsADirectoryError
            If 'input_file' or 'output_file' is an existing directory.

        NotADirectoryError
            If the parent of 'output_file' exists but is not a directory.

        PermissionError
            If 'input_file' is a file that cannot be read.

        ValueError
            If the list of object names is empty or contains empty names, the
            file contains no object names, 'catalog' is empty, or
            'col_width' is not positive.

        RuntimeError
            If every query fails or returns no data.

    -----
    Notes
    -----
        1. INPUT
            - In an input file, lines starting with '#' and empty lines are
              ignored. Only the first whitespace-separated column is read.
              Therefore, names that contain spaces must be written with
              underscores (e.g. 'HD_91316').

            - VizieR resolves the object names with Sesame, the name resolver
              of the Centre de Données astronomiques de Strasbourg (CDS).
              Sesame queries SIMBAD, NED and VizieR. Before the query, the
              names are therefore normalized to the format that Sesame expects.
              Underscores are replaced by spaces, and repeated spaces are
              collapsed ('HD_91316' → 'HD 91316', 'BD+60_2522' → 'BD+60 2522').

            - The list or file of names is read with '_read_object_names', and
              the names are normalized with '_normalize_name'. Both helpers are
              defined in 'support/tex/tex_support.py', and 'querysimbad' also
              uses them.

        2. QUERY
            - The function requests all catalog columns (columns=["**"]) and
              keeps only the first row returned for each object (row_limit=1).
              This row is the first match within the default search radius of
              astroquery.vizier, because the function does not set the radius.
              In crowded fields, the user must therefore check that this match
              is the intended star.

            - A failed query issues a warning, and the object is kept as an
              empty row.

        3. OUTPUT
            - The order of the input objects is preserved.

            - The header contains the column 'Object', followed by every
              catalog column.

            - Columns are left-aligned and padded with spaces to 'col_width'
              characters. Values longer than 'col_width' are not truncated, so
              they merge with the next column. Therefore, 'col_width' should be
              increased for catalogs with long fields (e.g. bibcodes, notes).

            - Objects without data have 'nan' in every catalog column.

    ----------
    References
    ----------
        - Ochsenbein, F., Bauer, P. & Marcout, J. 2000, A&AS, 143, 23.
        - Ginsburg, A., Sipőcz, B. M., Brasseur, C. E. et al. 2019,
          AJ, 157, 98.
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PYTHON #####
    from astroquery.vizier import Vizier
    from tqdm import tqdm
    import warnings


    # ##### PANORAMA #####
    from .support.package.package_style import _PanoramaUserWarning
    from .support.tex.tex_support import _check_output_file, _normalize_name, _read_object_names
    from .support.units.units_support import _check_integer, _check_string


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    object_names = _read_object_names(input_file)  # Validates the list or the file and reads the names
    #
    catalog = _check_string(catalog, "catalog", "VizieR catalog identifier", " (e.g. 'I/239/hip_main')")
    #
    output_file = _check_output_file(output_file)
    #
    col_width = _check_integer(col_width, "col_width", "Column width", "in characters", "positive")


    # ####################  COMPUTATION  ####################
    # ##########  NORMALIZE NAMES FOR SEARCHING  ##########
    norm_names = [_normalize_name(n) for n in object_names]  # Names used for the queries; the original ones label the output rows


    # ##########  CONFIG  ##########
    viz     = Vizier(columns=["**"], row_limit=1)  # All catalog columns, first matching row only
    results = {}  # Original name -> first catalog row (None if not found or failed)
    columns = None  # Catalog column names, unknown until the first successful query


    # ##########  QUERY  ##########
    # ##### MAKE QUERIES #####
    for orig, norm in tqdm(
                           zip(object_names, norm_names),
                           total=len(object_names),
                           desc="Querying VizieR..."
                          ):
        try:
            res = viz.query_object(norm, catalog=catalog)  # TableList with one table per matching catalog
            if res:  # Empty TableList if the object has no entry in the catalog
                table = res[0]
                if columns is None:  # Column names taken from the first successful query
                    columns = table.colnames
                results[orig] = table[0]  # First matching row (row_limit=1)
            else:
                results[orig] = None
        except Exception as e:
            warnings.warn(f"VizieR query for '{orig}' failed ({e}).", _PanoramaUserWarning, stacklevel=2)  # Non-fatal: the loop goes on with the next object
            results[orig] = None


    # ##### CHECKS #####
    if columns is None:  # No query returned data, so there is no table to write
        raise RuntimeError("No successful VizieR queries.")


    # ####################  OUTPUT  ####################
    with open(output_file, "w", encoding="utf-8") as f:
        header = ''.join(f"{c:<{col_width}}" for c in ["Object"] + columns)  # Left-aligned, fixed-width columns
        f.write(header + "\n")

        for obj in object_names:  # Input order, not query completion order
            row = results[obj]
            if row is None:
                values = ["nan"] * len(columns)  # Keep the row so that the input order is preserved
            else:
                values = [str(row[c]) for c in columns]  # Masked values are written as '--' by astropy

            line = ''.join(f"{v:<{col_width}}" for v in [obj] + values)
            f.write(line + "\n")




# ==============================
def querysimbad(
                input_file  : str | Path | list[str],
                output_file : str | Path | None = None
    ) -> dict[str, dict]:
    """
    Query SIMBAD for the coordinates, spectral type, B and V magnitudes and parallax of a list of objects.

    ----------
    Parameters
    ----------
        input_file : str | Path | list[str]
            Either a non-empty list of object names or the path and filename of
            a text file that contains the object names in its first column. The
            file follows the same format as in 'queryviz'.

        output_file : str | Path | None, optional
            Path and filename of a tab-separated output file. If None, the
            results are returned but not written. Default is None.

    -------
    Returns
    -------
        results_dict : dict[str, dict]
            A dictionary keyed by the input object names; each value is a
            dictionary containing the following key-value pairs:
                - 'main_id' : str
                    SIMBAD main identifier, or '' if the object is not found.

                - 'ra' : float
                    Right ascension (ICRS, epoch J2000) in degrees, or NaN if
                    not available.

                - 'dec' : float
                    Declination (ICRS, epoch J2000) in degrees, or NaN if not
                    available.

                - 'ra_hms' : str
                    Right ascension as 'hh:mm:ss.ss', or '' if not available.

                - 'dec_dms' : str
                    Declination as '±dd:mm:ss.s', or '' if not available.

                - 'sp_type' : str
                    Spectral type, or '' if not available.

                - 'B' : float
                    Johnson B magnitude in mag, or NaN if not available.

                - 'V' : float
                    Johnson V magnitude in mag, or NaN if not available.

                - 'B-V' : float
                    Observed B - V color in mag, or NaN if any of the two
                    magnitudes is not available.

                - 'plx' : float
                    Parallax in mas, or NaN if not available.

    ------
    Raises
    ------
        TypeError
            If any input has the wrong type.

        FileNotFoundError
            If 'input_file' is a path that does not exist, or the directory
            of 'output_file' does not exist.

        IsADirectoryError
            If 'input_file' or 'output_file' is an existing directory.

        NotADirectoryError
            If the parent of 'output_file' exists but is not a directory.

        PermissionError
            If 'input_file' is a file that cannot be read.

        ValueError
            If the list of object names is empty or contains empty names, or
            the file contains no object names.

        RuntimeError
            If the SIMBAD service cannot be configured (e.g. no internet
            connection).

    -----
    Notes
    -----
        1. INPUT
            - Names are read and normalized as in 'queryviz': underscores are
              replaced by spaces, and repeated spaces are collapsed.

        2. QUERY
            - The function supports two astroquery APIs. The TAP-based API
              (>= 0.4.8) uses the fields 'sp_type', 'B', 'V' and 'plx_value',
              whereas the legacy API uses 'sp', 'flux(B)', 'flux(V)' and 'plx'.

            - An object that is not found, or whose query fails, issues a
              warning. Its entry keeps the empty values of the template, so
              that the input order is preserved.

        3. PHYSICAL INTERPRETATION
            - The intrinsic color of O and early-B stars is (B - V)_0 ≈ -0.26
              to -0.32 mag. Therefore, 'B-V' provides a first estimate of the
              color excess E(B - V) = (B - V) - (B - V)_0 and of the extinction
              A_V ≈ 3.1 * E(B - V).

            - The spectral types in SIMBAD are compiled from sources of
              heterogeneous quality. For OB stars, homogeneous classifications
              (e.g. GOSSS, IACOB) are preferable when they are available.

        4. OUTPUT
            - If 'output_file' is given, the function writes a tab-separated
              table. Its columns are 'Object', followed by the keys above.

    ----------
    References
    ----------
        - Wenger, M., Ochsenbein, F., Egret, D. et al. 2000, A&AS, 143, 9.
        - Ginsburg, A., Sipőcz, B. M., Brasseur, C. E. et al. 2019,
          AJ, 157, 98.
        - Astropy Collaboration, Price-Whelan, A. M., Lim, P. L. et al. 2022,
          ApJ, 935, 167.
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PYTHON #####
    from astropy.coordinates import SkyCoord
    import astropy.units as u
    from astroquery.simbad import Simbad
    import numpy as np
    from tqdm import tqdm
    import warnings


    # ##### PANORAMA #####
    from .support.package.package_style import _PanoramaUserWarning
    from .support.tex.tex_support import _check_output_file, _get_simbad_field, _normalize_name, _read_object_names, _to_float


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    object_names = _read_object_names(input_file)  # Validates the list or the file and reads the names
    #
    output_file = _check_output_file(output_file, allow_none=True)  # None: results are only returned


    # ##########  DICTIONARY  ##########
    results_dict = {}  # Filled with one entry per input object (keys are the input names)


    # ####################  PARAMETERS  ####################
    # ##########  COLUMN LOOKUP  ##########
    # Result key -> column names to try in the SIMBAD table (TAP name of astroquery >= 0.4.8 first, legacy name second)
    candidates = {
                  'main_id' : ("main_id", "MAIN_ID"),
                  'ra'      : ("ra", "RA"),
                  'dec'     : ("dec", "DEC"),
                  'sp_type' : ("sp_type", "SP_TYPE"),
                  'B'       : ("B", "FLUX_B"),
                  'V'       : ("V", "FLUX_V"),
                  'plx'     : ("plx_value", "PLX_VALUE"),
                 }


    # ##########  OUTPUT COLUMNS  ##########
    # Order of the columns of 'output_file' (after 'Object')
    output_keys = ['main_id', 'ra', 'dec', 'ra_hms', 'dec_dms', 'sp_type', 'B', 'V', 'B-V', 'plx']


    # ####################  COMPUTATION  ####################
    # ##########  CONFIG  ##########
    # The astroquery SIMBAD interface changed in version 0.4.8 (TAP service, new field names): the new names are tried first and the legacy ones as a fallback
    simbad = Simbad()  # Independent instance, so the global Simbad configuration is not modified
    try:
        simbad.add_votable_fields("sp_type", "B", "V", "plx_value")  # Field names of astroquery >= 0.4.8
    except Exception:
        try:
            simbad = Simbad()  # Fresh instance: the failed call may have left the previous one half-configured
            simbad.add_votable_fields("sp", "flux(B)", "flux(V)", "plx")  # Field names of astroquery < 0.4.8
        except Exception as e:
            raise RuntimeError(f"SIMBAD service could not be configured (internet connection required): {e}") from e


    # ##########  QUERY  ##########
    for orig in tqdm(object_names, desc="Querying SIMBAD..."):
        # Template with every key set to its "not available" value, so that missing data never leave a key undefined
        entry = {
                 'main_id' : '',
                 'ra'      : np.nan,
                 'dec'     : np.nan,
                 'ra_hms'  : '',
                 'dec_dms' : '',
                 'sp_type' : '',
                 'B'       : np.nan,
                 'V'       : np.nan,
                 'B-V'     : np.nan,
                 'plx'     : np.nan,
                }
        try:
            table = simbad.query_object(_normalize_name(orig))  # SIMBAD resolves names with spaces, not underscores
            if table is not None and len(table) > 0:
                row = table[0]  # Only the first (best) match is used


                # ##### IDENTIFIER & SPECTRAL TYPE #####
                entry['main_id'] = str(_get_simbad_field(row, 'main_id', candidates) or '').strip()  # '' if missing or masked
                entry['sp_type'] = str(_get_simbad_field(row, 'sp_type', candidates) or '').strip()


                # ##### COORDINATES #####
                ra  = _get_simbad_field(row, 'ra', candidates)
                dec = _get_simbad_field(row, 'dec', candidates)
                if ra is not None and dec is not None:
                    if isinstance(ra, str):  # Legacy API: sexagesimal strings ('hh mm ss.s', '±dd mm ss')
                        coord = SkyCoord(ra, dec, unit=(u.hourangle, u.deg), frame="icrs")
                    else:  # TAP API: decimal degrees
                        coord = SkyCoord(float(ra) * u.deg, float(dec) * u.deg, frame="icrs")
                    entry['ra']      = float(coord.ra.deg)
                    entry['dec']     = float(coord.dec.deg)
                    entry['ra_hms']  = coord.ra.to_string(unit=u.hourangle, sep=":", precision=2, pad=True)  # 'hh:mm:ss.ss'
                    entry['dec_dms'] = coord.dec.to_string(unit=u.deg, sep=":", precision=1, alwayssign=True, pad=True)  # '±dd:mm:ss.s'


                # ##### PHOTOMETRY & PARALLAX #####
                entry['B']   = _to_float(_get_simbad_field(row, 'B', candidates))  # NaN if missing or masked
                entry['V']   = _to_float(_get_simbad_field(row, 'V', candidates))
                entry['B-V'] = entry['B'] - entry['V']  # NaN if any magnitude is missing
                entry['plx'] = _to_float(_get_simbad_field(row, 'plx', candidates))  # mas
            else:
                warnings.warn(f"Object '{orig}' not found in SIMBAD.", _PanoramaUserWarning, stacklevel=2)
        except Exception as e:
            warnings.warn(f"SIMBAD query for '{orig}' failed ({e}).", _PanoramaUserWarning, stacklevel=2)  # Non-fatal: the empty template is kept

        results_dict[orig] = entry  # Insertion order = input order


    # ####################  OUTPUT  ####################
    # ##########  WRITE OUTPUT  ##########
    if output_file is not None:
        with open(output_file, "w", encoding="utf-8") as f:
            f.write("\t".join(["Object"] + output_keys) + "\n")  # Header row
            for obj, entry in results_dict.items():
                f.write("\t".join([obj] + [str(entry[k]) for k in output_keys]) + "\n")  # One tab-separated row per object


    # ##########  RESULTS  ##########
    return results_dict




# ========================================================================
# ============================== MATPLOTLIB ==============================
# ========================================================================

# ==============================
def read_pkl(
             filename : str | Path,
             show     : bool = True
    ) -> Figure:
    """
    Open a matplotlib figure stored in a pickle file, so that it can be displayed and edited again.

    ----------
    Parameters
    ----------
        filename : str | Path
            Path and filename of the pickle file containing the matplotlib
            figure.

        show : bool, optional
            If True, display the figure with plt.show(). Default is True.

    -------
    Returns
    -------
        fig : Figure
            The loaded matplotlib.figure.Figure. Its elements (e.g. labels,
            limits, annotations) can be modified, and the figure can be saved
            again.

    ------
    Raises
    ------
        TypeError
            If 'filename' is not a string or a pathlib.Path, or 'show' is not
            a boolean.

        FileNotFoundError
            If the file does not exist.

        IsADirectoryError
            If the path points to a directory.

        PermissionError
            If the file cannot be read.

        RuntimeError
            If the file cannot be unpickled or does not contain a figure.

    -----
    Notes
    -----
        - Only pickle files from trusted sources should be opened, because
          unpickling can execute arbitrary code.

        - A pickled figure is tied to the matplotlib version that created it.
          Loading it with a different version may fail or produce a different
          rendering.

        - Figures created with LaTeX text keep text.usetex=True. Therefore,
          LaTeX and the preamble packages used to create them must be available
          to draw them again.

        - With a non-interactive backend (e.g. 'Agg'), show=True opens no
          window.

        - A figure is saved together with its pickle file by 'savefig_pkl'.

    ----------
    References
    ----------
        - Hunter, J. D. 2007, CSE, 9, 90.
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PYTHON #####
    from matplotlib.figure import Figure
    import matplotlib.pyplot as plt
    import pickle


    # ##### PANORAMA #####
    from .support.tex.tex_support import _check_input_file
    from .support.units.units_support import _check_bool


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    filename = _check_input_file(filename, "filename", "Pickle file", "pickle file")
    #
    _check_bool(show, "show", "Display flag")


    # ####################  COMPUTATION  ####################
    try:
        with open(filename, "rb") as f:
            fig = pickle.load(f)  # Unpickled figures are registered with pyplot
    except Exception as e:
        raise RuntimeError(f"An error occurred while loading the figure from '{filename}': {e}") from e

    if not isinstance(fig, Figure):  # A valid pickle file may contain any Python object
        raise RuntimeError(f"File '{filename}' does not contain a matplotlib figure. Got {type(fig).__name__}.")


    # ####################  OUTPUT  ####################
    if show:
        plt.show()  # Inline backend: displays the figure; interactive backends: opens a window
    return fig




# ==============================
def savefig_pkl(
                fig      : Figure,
                filename : str | Path,
                formats  : list[str] | tuple[str, ...] = ("pdf",),
                dpi      : int | float = 500,
                close    : bool = True
    ) -> list[Path]:
    """
    Save a figure following the PANORAMA conventions, together with a pickle copy for later editing.

    ----------
    Parameters
    ----------
        fig : Figure
            matplotlib.figure.Figure to save.

        filename : str | Path
            Path and base filename, without extension. If a known extension is
            given, it is removed. For example, 'figs/HD91316_SiIII' produces
            'figs/HD91316_SiIII.pdf' and 'figs/HD91316_SiIII.pkl'.

        formats : list[str] | tuple[str, ...], optional
            Image formats to write. Any format supported by Figure.savefig is
            valid (e.g. 'pdf', 'png', 'eps'). A single format given as a string
            is also accepted. Default is ('pdf',).

        dpi : int | float, optional
            Resolution of the raster elements and formats, in dots per inch.
            The resolution must be finite and positive. Default is 500.

        close : bool, optional
            If True, close the figure after saving it to free memory.
            Default is True.

    -------
    Returns
    -------
        written_files : list[Path]
            Paths of the written files. The image files come first, and the
            pickle file comes last.

    ------
    Raises
    ------
        TypeError
            If any input has the wrong type.

        ValueError
            If 'formats' is empty, contains an empty format or 'pkl', or
            'dpi' is not finite or not positive.

        FileNotFoundError
            If the output directory does not exist.

        IsADirectoryError
            If 'filename' is an existing directory.

        NotADirectoryError
            If the parent of 'filename' exists but is not a directory.

    -----
    Notes
    -----
        - The function applies the following saving convention:
                fig.align_xlabels()
                fig.align_ylabels()
                fig.savefig(filename, format='pdf', dpi=dpi, bbox_inches='tight', pad_inches=0.01)
                plt.close(fig)

        - The pickle copy is written before the figure is closed. It can be
          reopened with 'read_pkl' to change labels, limits or annotations
          after referee comments, without rerunning the analysis (e.g. MCMC
          fits).

    ----------
    References
    ----------
        - Hunter, J. D. 2007, CSE, 9, 90.
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PYTHON #####
    from matplotlib.figure import Figure
    import matplotlib.pyplot as plt
    import pickle


    # ##### PANORAMA #####
    from .support.tex.tex_support import _check_output_file
    from .support.units.units_support import _check_bool, _check_instance, _check_real, _check_string


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    fig = _check_instance(fig, "fig", "Figure", Figure, "a matplotlib Figure")
    #
    filename = _check_output_file(filename, name="filename", label="Base filename")
    #
    if isinstance(formats, str):  # Allow a single format given as a string
        formats = (formats,)
    formats = _check_instance(formats, "formats", "Image formats", (list, tuple), "a list or tuple of strings")
    if len(formats) == 0:
        raise ValueError("Image formats 'formats' must contain at least one format. Got an empty sequence.")
    for i, fmt in enumerate(formats):
        _check_string(fmt, f"formats[{i}]", "Image format", allow_empty=True)  # Empty formats are rejected below, with their own message
        if not fmt.strip().lstrip("."):
            raise ValueError(f"Image formats 'formats' must not contain empty formats. Got '{fmt}'.")
        elif fmt.strip().lower().lstrip(".") == "pkl":
            raise ValueError(f"Image formats 'formats' must not include 'pkl' (the pickle copy is always written). Got {formats}.")
    #
    dpi = _check_real(dpi, "dpi", "Figure resolution", "dots per inch", "positive")
    #
    _check_bool(close, "close", "Close flag")


    # ##########  BASE FILENAME  ##########
    formats = [fmt.strip().lower().lstrip(".") for fmt in formats]  # Normalized formats (e.g. '.PDF' → 'pdf')
    if filename.suffix.lower().lstrip(".") in formats + ["pkl"]:  # Remove a known extension
        filename = filename.with_suffix('')


    # ####################  OUTPUT  ####################
    # ##########  SAVE  ##########
    # ##### AXIS ALIGNMENT #####
    fig.align_xlabels()  # Align the x labels of the subplots of the same row
    fig.align_ylabels()  # Align the y labels of the subplots of the same column

    written_files = []  # Paths in the order they are written


    # ##### IMAGE FORMATS #####
    for fmt in formats:
        path = filename.with_name(f"{filename.name}.{fmt}")  # with_name keeps dots of the base name (with_suffix would replace them)
        fig.savefig(path, format=fmt, dpi=dpi, bbox_inches="tight", pad_inches=0.01)  # PANORAMA saving convention
        written_files.append(path)


    # ##### PICKLE #####
    path = filename.with_name(f"{filename.name}.pkl")
    with open(path, "wb") as f:
        pickle.dump(fig, f)  # Written before closing, so that the figure can be reopened with 'read_pkl'
    written_files.append(path)


    # ##### CLOSE #####
    if close:
        plt.close(fig)  # Free memory


    # ##########  RESULTS  ##########
    return written_files
