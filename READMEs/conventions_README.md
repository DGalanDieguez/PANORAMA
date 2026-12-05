# PANORAMA — Contributing and Code Conventions

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT + citation](https://img.shields.io/badge/License-MIT%20%2B%20citation-yellow.svg)](../LICENSE)
> How to add a module to PANORAMA and the code, documentation, tutorial and check conventions shared by every module.

[← Back to the main README](../README.md)

---
<br>

## Table of Contents
- [1. Adding a Module](#1-adding-a-module)
  - [1.1. Development Folder](#11-development-folder)
- [2. Code Conventions](#2-code-conventions)
  - [2.1. Language](#21-language)
  - [2.2. Public vs. Internal Code](#22-public-vs-internal-code)
  - [2.3. Module Layout](#23-module-layout)
  - [2.4. Function Signatures](#24-function-signatures)
  - [2.5. Function Body](#25-function-body)
  - [2.6. Imports](#26-imports)
  - [2.7. Code Style](#27-code-style)
  - [2.8. Files and Directories](#28-files-and-directories)
  - [2.9. Input Validation](#29-input-validation)
  - [2.10. Docstrings](#210-docstrings)
  - [2.11. Returned Results](#211-returned-results)
  - [2.12. Figures](#212-figures)
  - [2.13. Scientific Consistency](#213-scientific-consistency)
  - [2.14. Module READMEs](#214-module-readmes)
  - [2.15. Tutorials](#215-tutorials)
  - [2.16. Writing Style](#216-writing-style)
  - [2.17. Checks](#217-checks)
  - [2.18. Terminal Output](#218-terminal-output)

---
<br>

## 1. Adding a Module
1. Create `src/panorama/<module>.py` with the public functions of the module. The package `__init__.py` detects the module automatically and exposes its functions as `panorama.<function>`, so that no other code needs to be changed.
2. Put the internal code of the module in `src/panorama/support/<module>/<module>_support.py`, with an `__init__.py` in `support/<module>/`, and its data files in `src/panorama/support/<module>/`. Data files are installed with the package if their extension is listed under `[tool.setuptools.package-data]` in `pyproject.toml`.
3. Add any new third-party dependency to `dependencies` in `pyproject.toml` and to the *Dependencies* table of the module README. A new dependency requires a technical justification. Dependencies used only by the tutorials (e.g. JupyterLab, PyQt6 for the interactive windows) go instead in the optional `tutorials` extra (`pip install -e ".[tutorials]"`).
4. Write `READMEs/<module>_README.md`, following the structure of the existing module READMEs (see [Section 2.14](#214-module-readmes)).
5. Add a row to the table of [Section 4 of the main README](../README.md#4-modules).
6. Add the tutorial notebook `Tutorials/<module>_tutorial.ipynb`, with its input data in `Tutorials/data_and_results/<module>/data/` and its outputs in `Tutorials/data_and_results/<module>/results/` (see [Section 2.15](#215-tutorials)), and a row to the tutorial table of [Section 6 of the main README](../README.md#6-tutorials).

Function names must be unique across modules, because all modules share the `panorama` namespace. Otherwise, a warning is issued on import. Modules whose names start with an underscore are not exposed.

<br>

### 1.1. Development Folder
New code and changes to existing code can be developed in the local folder `Dev/`, at the root of the repository, before they are copied to `src/panorama/`. The folder is not tracked by git (`.gitignore`), and PANORAMA ignores it until `panorama.activate_dev()` is called.

* **Layout.** `Dev/` has the same layout as `src/panorama/`, but it contains only the files under development. A file of `Dev/` replaces the whole file of `src/panorama/` with the same relative path (e.g. `Dev/spec.py` replaces `src/panorama/spec.py`, and `Dev/support/spec/spec_support.py` replaces `src/panorama/support/spec/spec_support.py`). Files absent from `Dev/` are imported from `src/panorama/`.
* **Imports.** The relative imports of `Dev/` are identical to those of `src/panorama/` (e.g. `from .support.units.units_support import _check_real`). New modules and new `support/<module>/` folders need no `__init__.py`, and the files `__init__.py` of `Dev/` are ignored. The files of `Dev/support/package/` are ignored with a warning, because the package infrastructure is installed once, when PANORAMA is imported.
* **Activation.** The folder is activated right after the import of the package:

  ```python
  import panorama
  panorama.activate_dev()            # Default: Dev/ at the root of the repository (editable installation)
  from panorama import <function>    # Version of Dev/ if its module is there, of src/panorama/ otherwise
  panorama.deactivate_dev()          # Back to src/panorama/ only, without restarting the session
  ```

  `activate_dev` prints the new and modified modules, and `panorama.functions()` also lists the functions of `Dev/`. A top-level file of `Dev/` that raises an error when it is imported is reported with a warning and skipped: a new module is not added, and a modified module keeps its former version. Files whose names start with an underscore (e.g. `Dev/_draft.py`) are never imported, so that they can hold drafts. Names imported before the call keep pointing to `src/panorama/`. A second call reloads the files edited after the first one, and another folder is activated with `panorama.activate_dev(dev_dir)`. `deactivate_dev` unloads the modules of `Dev/` and rebuilds the namespace, so that PANORAMA uses only `src/panorama/` again; the names imported while the folder was active must then be imported again. Restarting the Python session (or the Jupyter kernel) also deactivates the folder.
* **Promotion.** Once the development of a new module or the modification of an existing one is complete, the developer must manually copy the final file(s), without modification, to the corresponding relative path under `src/panorama/` (e.g. `Dev/support/spec/spec_support.py` to `src/panorama/support/spec/spec_support.py`). After copying, the corresponding file(s) must be deleted from `Dev/`. This is essential because, as long as a copy remains in `Dev/`, it will overwrite the corresponding file in `src/panorama/` whenever the `Dev/` folder is activated. If a new `support/<module>/` folder is introduced, its `__init__.py` must also be created in `src/panorama/`. Finally, update the relevant READMEs and the tutorial, following the same procedure as for any other code change.
* **Limitations.** The files of `Dev/` lie outside the package directory. Therefore, the last line of the tracebacks of their errors is not colored, and their warnings point to the line of `Dev/` that issues them (see [Section 2.18](#218-terminal-output)).

---
<br>

## 2. Code Conventions
The following conventions are mandatory for every function: public functions, internal helpers under `support/`, class methods and nested functions. When existing code is modified, they apply to all of the delivered code, not only to the new lines. The `tex` module (`tex.py`, `tex_README.md` and `tex_tutorial.ipynb`) is the reference implementation, and cases not covered below follow its example. The model for the physical explanations of the tutorials is `units_tutorial.ipynb`.

<br>

### 2.1. Language
* All code, comments, docstrings, variable names, error messages, READMEs and tutorials must be written in English, using American spelling consistently (*modeling*, *color*, *normalization*, *center*).

<br>

### 2.2. Public vs. Internal Code
* Only the functions that belong to the package API are public. These are the functions exported by `panorama` (`from panorama import ...`) and documented in the *Function Reference* of the module README. **Everything else always starts with an underscore**, even inside something that is already private. This rule covers the helpers and classes of `support/` (`_check_input_file`, `_ContinuumFit`), **every method of the private classes** (also when it is called from outside the class, e.g. `_ContinuumFit._save`), the methods connected as Matplotlib or other callbacks (`_on_key`, `_on_click`), nested functions (`_normalize`), and class and static methods.
* Outside the API, only three kinds of names carry no underscore. These are Python special methods (`__init__`, `__call__`, ...), methods that override a method of an external base class and are called by name by the library, and names required by external tools (e.g. pytest `test_*` functions). Examples of such overriding methods are `do_GET` and `log_message` of `http.server.BaseHTTPRequestHandler`, which are marked with a comment such as `# Overrides BaseHTTPRequestHandler.do_GET; name fixed by the library`. A double leading underscore (`__name`) is never used outside special methods, because it triggers Python's name mangling.
* Renaming a private function or method to follow this rule does not change the public API. However, every call in the package, including those in other `support/` files, and the *Internal Structure* table of the README must be updated. Tutorials and the usage sections of the READMEs, which are all sections except *Internal Structure*, never call private functions, classes or methods. These names appear only in the *Internal Structure* table.
* Everything under `support/` is internal and may change without notice.
* **Helpers always live in `support/`.** The files of `src/panorama/` (the public modules, e.g. `tex.py`, `spec.py`, and the package `__init__.py`) define only public functions. They contain no private (`_name`) function or class, no nested function and no class inside a function. Every helper is a module-level function of `src/panorama/support/<module>/<module>_support.py`, or a private class when it needs shared state or callbacks. The helper is imported in the `PANORAMA` sub-subsection of `MODULES & PACKAGES` of the function that uses it. The values that a former nested function captured from its enclosing function are passed as explicit arguments. The private helpers of the package `__init__.py` live in `src/panorama/support/package/package_support.py`, and the helpers that style the terminal output of the whole package live in `src/panorama/support/package/package_style.py` (see [Section 2.18](#218-terminal-output)). Nested functions are allowed only inside the functions and methods of `support/`, for logic that makes no sense outside them.
* Logic shared by several functions (e.g. the normalization of object names, the validation of an argument or an astronomical computation) must be moved to a helper in `src/panorama/support/<module>/<module>_support.py` instead of being duplicated. The *Internal Structure* table of the module README must then be updated. Existing helpers of other modules are reused rather than rewritten: `_check_input_file` / `_check_output_file` (`support/tex/tex_support.py`) for file arguments and `_check_real` (`support/units/units_support.py`) for scalar real numbers.
* The existing API (function names, signatures, dictionary keys and output formats) must be preserved unless a change is explicitly required. PANORAMA supports Python ≥ 3.10.

<br>

### 2.3. Module Layout
* Every module starts with a module docstring that describes its purpose. After a blank line, the docstring continues with the list `Conventions shared by every function in this module:`, or `... every object ...` in data-only modules such as `spec_OBlines.py`.
* The docstring is followed by `from __future__ import annotations`. This import is required because the imports live inside the functions. Therefore, annotations such as `Path`, `Figure` or `np.ndarray` must not be evaluated at definition time.
* Exactly one blank line separates `from __future__ import annotations` from the `INIT` section or the first group title.
* Any other module-level import goes in an `INIT` section, formatted as a group title, under a `MODULES & PACKAGES` header. An explanatory string states why the import cannot live inside the function. Module-level constants also go in `INIT`, including in data-only modules such as `spec_OBlines.py`, and each block of constants has its own level-1 header.
* Functions are grouped by topic (e.g. `BIB`, `QUERY`, `MATPLOTLIB` in `tex.py`). Each group starts with a three-line title in uppercase. The central line has exactly 30 `=` on each side of the name, and the top and bottom lines have the same length as the central one:

```python
# =================================================================
# ============================== BIB ==============================
# =================================================================
```

* Every module-level `def` or `class` is immediately preceded by the separator `# ==============================` (30 `=`). Consecutive functions are separated by four blank lines. A group title is preceded by four blank lines, except the first one of the module (see above), and it is followed by one blank line.
* Nested functions carry no separator. Consecutive nested functions are separated by a line containing only `#`.

<br>

### 2.4. Function Signatures
Every function, without exception, uses this layout:

```python
# ==============================
def queryviz(
             input_file  : str | Path | list[str],
             catalog     : str,
             output_file : str | Path = "vizier_output.txt",
             col_width   : int = 15
    ) -> None:
```

* `def function_name(` is written on its own line, with one argument per line, even for single-argument functions (including `self` and `cls` in methods).
* Arguments start in the column right after the opening parenthesis, and names are padded so that the colons are vertically aligned.
* Exactly one space is written on each side of the colon (`name : type`) and of the `=` of default values (`col_width : int = 15`).
* No trailing comma is written after the last argument.
* The closing parenthesis goes on its own line, indented four spaces more than the `def`, followed by ` -> return_type:`. The return type is always annotated, including `-> None`, and full types are kept (`list[str] | tuple[str, ...]`, `dict[str, dict]`).

<br>

### 2.5. Function Body
After the docstring, the body is divided into the following level-1 sections, in this order and omitting only those that are not needed: `MODULES & PACKAGES`, `INPUTS VALIDATION`, `PARAMETERS`, `COMPUTATION`, `PLOTTING` and `OUTPUT`.

* `INPUTS VALIDATION` contains, when needed and in this order, the subsections `VALUES` (validation of the arguments, one argument per block separated by a line containing only `#`), `FUNCTIONS` (the nested helper functions, all defined here and only in the functions and methods of `support/`), `DICTIONARY` (initialization of `results_dict`) and any further preparation of the validated inputs (e.g. `BASE FILENAME`).
* `COMPUTATION`, `PLOTTING` and `OUTPUT` are divided into descriptive subsections (e.g. `READING`, `CHECKS`, `QUERY`, `SAVE`, `RESULTS`); alternative branches are named `OPTION 1: ...`, `OPTION 2: ...`. Loose comments (e.g. `# Title & legend`) are never used as block titles. A header of the right level is used instead.
* Section headers have three levels, in uppercase and with the exact number of `#` and spaces:

```python
# ####################  SECTION  ####################
# ##########  SUBSECTION  ##########
# ##### SUB-SUBSECTION #####
```

* Header names are in uppercase, with words separated by spaces (`MODULES & PACKAGES`, not `MODULES&PACKAGES`). Each header is preceded by two blank lines, except when it directly follows another header (no blank line) or the docstring (one blank line).
* Nested functions carry no section headers: their body follows the docstring directly.
* **Classes:** the class header is written on a single line (`class _Name:` or `class _Name(Base):`), and the class docstring documents the constructor *Parameters* (and *Notes* when needed). Methods are grouped by level-1 headers: `CONFIGURATION` for class attributes, `REGISTRATION`, `INIT`, and then topics such as `READING`, `FIGURE`, `EDITING`, `SAVING`, `EVENTS`, `HELPERS`, `PUBLIC API`. Therefore, method bodies use level-2 sections and level-3 subsections, in the order given above (e.g. `# ##### VALUES #####` inside `# ##########  INPUTS VALIDATION  ##########`). Consecutive methods of a group are separated by a line containing only `#`. Every method starts with an underscore (see [Section 2.2](#22-public-vs-internal-code)) and documents its *Parameters* (if it takes arguments besides `self` / `cls`) and *Returns* (including `None`).

<br>

### 2.6. Imports
* Imports are placed inside each function, in the `MODULES & PACKAGES` section. Nested functions use the imports of the enclosing function.
* They form a single block sorted alphabetically by full module name, case-insensitively and regardless of whether the statement is `import x` or `from x import y`. The standard library is not separated from third-party packages. Names within each `from ... import ...` are also sorted alphabetically.
* If the function uses internal PANORAMA imports (including imports between `support/` files), the section is split into the sub-subsections `PYTHON` (standard library and third-party) and `PANORAMA`.
* Only the names that the function uses are imported (including types used in `isinstance`, such as `Figure`). New dependencies require a technical justification.

<br>

### 2.7. Code Style
* Ordinary assignments have exactly one space on each side of `=`. In contrast, keyword arguments in calls have no spaces around `=` (`row_limit=1`), also in multi-line calls.
* The `=` of consecutive single-line assignments forming a logical block (same indentation, no blank line or comment between them) is vertically aligned, unless the alignment reduces readability. Multi-line assignments are never aligned with their neighbors, and they have exactly one space before their `=`.
* In multi-line calls, lists and dictionaries, the elements start right after the opening bracket, and the closing bracket goes on its own line, aligned under the opening bracket. No trailing comma follows the last argument of a call. The 4-space hanging indentation of PEP 8 is not used:

```python
    results_dict.update({
                         'keys' : dup_keys,
                         'dois' : dup_dois,
                        })
```

* Literal dictionaries with several entries use one key per line, the `'key' : value` format with aligned colons and a trailing comma after every entry. Dictionary comprehensions keep the conventional syntax.
* Dictionary keys use single quotes, also when accessed (`row['ra']`, `data.get('ra')`) and in lists of key names; all other strings (messages, paths, file modes, formats, values) use double quotes. The empty string is always written `''` (as in the `results_dict` templates). Messages with variables use f-strings.
* Comments start with an uppercase letter, unless they start with a symbol, a variable or a code identifier (e.g. `# sec(z) = 1 / sin(alt)`). They do not end with a period, and inline comments are separated from the code by two spaces. Comments explain the why, the units or the expected format rather than what the code already says. Inside functions, bare strings are never used as comments. A multi-line explanation is written as a block of `#` lines right below the header it refers to.
* At module level, a block of constants (or of `INIT` imports) is preceded, right below its header, by an explanatory string made of `-` items (wrapped as described in [Section 2.10](#210-docstrings)), with no blank line before the code it describes:

```python
# ####################  LINE COLORS  ####################
"""
- Matplotlib colors of the lines: H and He by species, metals by element
"""
_LINE_COLORS = {
                'H I'  : "tab:red",
                'He I' : "tab:blue",
               }
```

* Indentation is four spaces, with no trailing whitespace. Every text file ends with exactly one newline character after its last line, with no blank lines at the end. Names are descriptive and consistent with astrophysical terminology (`object_names`, `cited_keys`, `written_files`).

<br>

### 2.8. Files and Directories
* Every file or directory argument, input or output, accepts both a `str` and a `pathlib.Path`. It is validated with `_check_path` (or `_check_input_file` / `_check_output_file`), which checks `isinstance(x, (str, os.PathLike))` and converts it to `Path` (see [Section 2.9](#29-input-validation)).
* Paths are manipulated with `Path`, and functions that return paths return `Path` objects (or `list[Path]`), never strings.
* Text files are always opened with `encoding="utf-8"`.
* Output directories are never created automatically: if the parent directory does not exist, an error is raised.
* Functions that accept a list of object names or a file of names follow the package convention. In the file, empty lines and lines starting with `#` are ignored, only the first column is read, and names containing spaces are written with underscores (e.g. `HD_91316`). The existing helpers `_read_object_names` and `_normalize_name` of `support/tex/tex_support.py` are reused instead of being rewritten.

<br>

### 2.9. Input Validation
All arguments must be validated, in the order of the signature, before any computation. This rule applies to public functions, to the private module-level helpers of `support/`, and to class constructors and the methods called from outside their class. Nested functions are exempt, because they receive already validated values. Matplotlib / HTTP callbacks are also exempt, because they must never raise exceptions. Instead, they report the errors. Validation repeated in several functions (e.g. `wave_lim`, `output_file`) is moved to a `support/` helper.

| Situation | Exception |
|---|---|
| Wrong type | `TypeError` |
| Correct type, invalid value (out of range, empty, non-finite) | `ValueError` |
| Required file or directory does not exist | `FileNotFoundError` |
| A file was expected but a directory was found | `IsADirectoryError` |
| The parent of an output exists but is not a directory | `NotADirectoryError` |
| File without read permission | `PermissionError` |
| External failure not attributable to the arguments (service down, corrupted file, all queries failed) | `RuntimeError` (chained with `from e`) |

* Non-fatal failures of a single element inside a loop (e.g. one catalog query) issue a `warnings.warn(...)` with a PANORAMA warning category (see [Section 2.18](#218-terminal-output)), and the loop continues and preserves the input order.
* Error messages never use the generic `Variable '<name>'`. Instead, they identify the argument by its physical quantity, scientific meaning or role, and they include its actual name in single quotes and the expected type, value or constraint, with units when relevant. They end with what was received: `Got {type(x).__name__}.` for types, `Got {x}.` for values, and the path between single quotes for files (e.g. `Wavelength range 'wave_lim' must satisfy min < max. Got (5000, 4000).`). The same argument gives the same message across the package.
* **Shared validators.** Arguments are always validated with the helpers of `support/`, never with inline `isinstance` checks, so that the same argument gives the same message in the whole package:

  | Argument | Helper | File |
  |---|---|---|
  | Real number | `_check_real(value, name, label, unit, constraint, allow_none, allow_inf, allow_nan)` | `support/units/units_support.py` |
  | Integer | `_check_integer(value, name, label, unit, constraint, allow_none)` | `support/units/units_support.py` |
  | Boolean flag | `_check_bool(value, name, label)` | `support/units/units_support.py` |
  | String | `_check_string(value, name, label, detail, allow_empty, allow_none)` | `support/units/units_support.py` |
  | Object of a given class (e.g. a dictionary or a matplotlib `Figure`) | `_check_instance(value, name, label, types, expected, allow_none)` | `support/units/units_support.py` |
  | Path (type and conversion to `Path`) | `_check_path(value, name, label, detail, allow_none)` | `support/tex/tex_support.py` |
  | Input file | `_check_input_file(file, name, label, kind)` | `support/tex/tex_support.py` |
  | Directory (existence, type and permissions) | `_check_directory(directory, name, label, kind, readable, writable, allow_none)` | `support/prismas/prismas_support.py` |
  | Output file | `_check_output_file(output_file, allow_none, name, label)` | `support/tex/tex_support.py` |
  | NumPy array | `_check_array(value, name, label, kind, size, ndim)` | `support/spec/spec_support.py` |

  The helpers check the type with `numbers.Real` / `numbers.Integral` (which also accept NumPy scalars), excluding booleans. They also check the finiteness (`ValueError` for non-finite values) and the constraints `positive`, `non-negative`, `non-zero` (integers) or an interval `(low, high, bounds)`. The unit passed in `unit` is shown in the type and constraint errors (e.g. `Minimum altitude 'min_alt' must lie in [0, 90] (in deg). Got 95.0.`). A constraint they do not cover (e.g. a minimum line width of 40 characters) is checked right after the helper call, with the same message format. When no helper fits a kind of argument used in several places, a new one is added to `support/` (or an existing one is extended) instead of writing the check inline. `isinstance` is still used to dispatch on the type of an argument that accepts several kinds (e.g. a path or an array). This dispatch is not a validation.
* Mandatory strings must also be non-empty (the default of `_check_string`). The elements of a container are identified by their index in the error messages (e.g. `'formats[1]'`). NumPy arrays are checked with `_check_array` (type, dimension, numeric kind and size). Lists and tuples are validated as containers and then element by element. Optional arguments (`... | None = None`) are validated only when they are not `None`. Functions are checked with `callable(x)`, and dictionaries are checked for their mandatory keys, value types and constraints.

<br>

### 2.10. Docstrings
* Every function and method has a NumPy-style docstring. Nested functions may be limited to the description, *Parameters* and *Returns*.
* The first line is a single sentence starting with an imperative verb (`Identify ...`, `Query ...`, `Save ...`) and ending with a period, never split over several lines.
* Sections appear in the order *Parameters*, *Returns*, *Raises*, *Notes* and *References*, only when relevant. Each title is placed between two lines of dashes of its own length, and its content is indented four spaces:

```text
    ----------
    Parameters
    ----------
        show : bool, optional
            If True, display the figure with plt.show(). Default is True.
```

* *Parameters* use the `name : type` format with exactly the same type as the signature. Arguments with a default value add `, optional` to the type, and their description ends with `Default is <value>.`. Units and examples (`e.g.`) are given when they help.
* In dash lists of docstrings and of module-level explanatory strings, continuation lines are aligned with the start of the item text, not with the dash, and lines are wrapped to a length similar to the rest of the docstring (about 79 characters). This rule does not apply to the descriptions of dictionary keys, which are indented four spaces below the key, or to `>>>` examples, formulas or URLs that cannot be split.
* *Returns* uses the name of the returned variable. For `-> None`, it states where the results are written.
* Every returned or nested dictionary is documented key by key (never grouping keys), with the type of each value, its physical or computational meaning, its units and sign convention when relevant, the order of the elements of tuples, and the value taken when the data is missing.
* *Raises* documents every exception the function raises explicitly. *Notes* documents assumptions, limitations, conventions, algorithms, particular cases, dependency-version compatibility (e.g. the `astroquery` 0.4.8 API change) and relations with other functions. When there is more than one topic, *Notes* is split into numbered uppercase topics.
* *References* use the A&A format, with three authors at most followed by `et al.`, and the ADS journal abbreviations (e.g. `Hunter, J. D. 2007, CSE, 9, 90`). They cite the equations, models, algorithms, databases and essential external packages used (e.g. VizieR, SIMBAD, `astroquery`). A reference longer than about 79 characters is split after the year, with the continuation aligned with the text of the item. References are never invented. Unverifiable details are reported to the maintainer instead.
* Docstrings, comments, error messages, printed outputs and figure labels are plain text, because they are not rendered as Markdown. In them, sub- and superscripts are written in ASCII notation (`log10(g / [cm s^-2])`, `v_esc`, `T_eff`, `R^2`) or, for simple powers that read well in a terminal, with Unicode characters (`σ²`, `µg/m³`). They are never written with `<sub>`/`<sup>` tags or `$`-delimited LaTeX. Matplotlib axis labels may use *mathtext* (`r"$T_\mathrm{eff}$ [K]"`).

<br>

### 2.11. Returned Results
* A single simple value (a list, a figure, a path) is returned directly. Functions that write their results to a file and have nothing to return use `-> None`.
* Several related results are returned in a single `results_dict`. This dictionary is initialized in the `DICTIONARY` subsection with every key that will be returned (`np.nan` for numbers, `''` for strings, `None` for tuples or objects, `{}`/`[]` for containers). At the end, it is updated with `results_dict.update({...})` and returned.
* If its keys are identifiers known only during the computation (e.g. object names), the dictionary is initialized empty, with a comment that explains why. In that case, a template with every key initialized is created inside the loop before it is filled.
* Keys, types and meanings are kept consistent with the docstring and the module README.

<br>

### 2.12. Figures
* Figures are saved with `savefig_pkl` (label alignment, `bbox_inches='tight'`, `pad_inches=0.01`, 500 dpi and a `.pkl` copy) instead of calling `fig.savefig` directly.
* They follow the A&A conventions of PANORAMA (e.g. a single-column width of 3.46 in), with axis labels giving units between square brackets (`Wavelength [Å]`).
* Functions that create figures accept a `show : bool` argument and return the figure without saving it. They work both with the inline backend of Jupyter (figure in the notebook) and with interactive backends (window). Interactive tools that wait for their window to be closed use `plt.show(block=True)`, which also blocks in IPython / Jupyter.

<br>

### 2.13. Scientific Consistency
* Physical definitions, units, coordinate systems (e.g. ICRS) and sign conventions of PANORAMA are preserved, and units are made explicit in names, docstrings or comments whenever they avoid ambiguity. Documented ranges and units match the ones validated in the code.
* Functions that depend on external services (SIMBAD, VizieR, ...) or on specific dependency versions support every version accepted by the package and document it in *Notes*.

<br>

### 2.14. Module READMEs
Each public module has a `READMEs/<module>_README.md` (model: `tex_README.md`) with the following parts: title, badges, a one-sentence summary and a link back to the main README; *Table of Contents*; *Overview* (including the conventions shared by the module); *Function Summary* (one table per group of functions); *Function Reference*; *Dependencies*; *Internal Structure*; *Tutorial* (what the tutorial covers, its data, which sections need internet or interactive windows, and how to open it); and *References* (including the references cited only in the tutorial, marked *(tutorial, Sect. X)*). For each function, the *Function Reference* gives the signature, a description, and the labels **Inputs:**, **Returns:**, **Raises:** and **Tutorial:**, each on its own line. The first two labels are followed by a blank line and their table, and the parameter table gives the units and defaults. **Raises:** is followed by the exceptions, and **Tutorial:** by a link to the module tutorial and the number and title of the section that explains the function. The README is a reference document. Therefore, the physical explanations live in the tutorial and are not repeated in the README. Signatures are copied from the code (without `def` and the final colon, closing parenthesis indented four spaces), and parameter types, return types, defaults, keys and exceptions must match the code exactly.

**Sub- and superscripts in READMEs.** GitHub does not render `_` or `^` in Markdown prose, and Unicode sub- and superscript characters exist only for a few symbols. In the prose and tables of every README, quantities with sub- or superscripts are therefore written with the HTML tags `<sub>` and `<sup>`, which GitHub also renders inside tables:

| Quantity | Written as | Rendered | Not written as |
|---|---|---|---|
| Effective temperature | `T<sub>eff</sub>` | T<sub>eff</sub> | `Teff`, `T_eff` |
| Rest wavelength | `λ<sub>0</sub>` | λ<sub>0</sub> | `λ0`, `λ₀` |
| Escape velocity | `v<sub>esc,eff</sub>` | v<sub>esc,eff</sub> | `v_esc,eff` |
| Surface gravity | `log<sub>10</sub>(g / [cm s<sup>−2</sup>])` | log<sub>10</sub>(g / [cm s<sup>−2</sup>]) | `log10(g / [cm s^-2])`, `log₁₀(g / [cm s⁻²])` |
| Powers | `T<sub>eff</sub><sup>4</sup>`, `10<sup>26</sup> W` | T<sub>eff</sub><sup>4</sup>, 10<sup>26</sup> W | `Teff⁴`, `10^26 W` |
| Time scale | `BJD<sub>TDB</sub>` | BJD<sub>TDB</sub> | `BJD_TDB` |
| Solar units | `R<sub>☉</sub>`, `log(L/L<sub>☉</sub>)` | R<sub>☉</sub>, log(L/L<sub>☉</sub>) | `R☉`, `log(L/L☉)` |
| Nested exponents | `10<sup>log g<sub>eff</sub></sup>` | 10<sup>log g<sub>eff</sub></sup> | `10^logg_eff` |

* Bare `_` and `^`, and Unicode sub- and superscript characters (`²`, `⁻`, `₁₀`...), are not used in the prose. Symbols that exist as characters of their own (Δλ, ℒ, Å, °, ±, √, ≈) are written as they are. The solar symbol ☉ is always a subscript of its quantity (`R<sub>☉</sub>`, `T<sub>eff,☉</sub>`), never a character attached to it (`R☉`).
* The minus sign of exponents is `−` (U+2212), not the hyphen. Multiple subscript labels are separated by commas inside the same tag (`T<sub>eff,☉</sub>`), and tags may be nested (`σ<sub>T<sub>0</sub></sub>`).
* Code names (arguments, keys, functions, variables and files) are written in backticks exactly as in the code (`logg_eff`, `'g_rad'`) and are never converted. In prose, the physical quantity takes its symbol (g<sub>eff</sub>) and the argument its code name (`logg_eff`). HTML tags are not used inside code blocks, signatures, backticks or section headings (in headings, they would change the anchors of the table of contents). Every tag is closed.

<br>

### 2.15. Tutorials
* Each module has a tutorial notebook `Tutorials/<module>_tutorial.ipynb`, whose model for the physical explanations is `units_tutorial.ipynb`. The notebook is delivered executed, with its outputs and figures, so that it can be read directly on GitHub. Its purpose is to explain in detail each function and the physics behind it, not only to run the function.
* **First cell** (Markdown): the title (`` # `panorama.<module>` — Tutorial ``), a one-sentence summary as a quote (`>`), the purpose of the notebook and the four steps used for each function, a numbered **Contents** list (sections, subsections with the function names, and *References*), the notation and units, where data are read and results written, and which sections require internet access or interactive windows.
* **Structure:** `## Imports` and `## Setup` (if needed), then one level-2 section per group of functions of the module, numbered and in the order of a typical workflow (`## 1. <Group>`). Each section opens with a Markdown paragraph on the physical context of the group and has one level-3 subsection per function (``### 1.1. `<function>` — <topic>``). Inverse pairs that share their physics (e.g. `wl2kmps` / `kmps2wl`) share a subsection. The notebook ends with `## References`.
* **Each subsection** has four blocks, written as level-4 headings in this order. `#### Physical background` gives the physical quantities, the equations in LaTeX with every symbol and unit defined, and the assumptions and limits of validity, with citations *Author Year*. For instrumental tools, this block is *Background*, with the scientific context of the data. `#### Usage` gives the call with its arguments, the arguments that matter and their units, the typical workflow and the related functions. `#### Example` contains one sentence describing the example, followed by its code cell(s). `#### Interpretation`, in a Markdown cell after the code, explains what the numbers and figures mean, which conclusions can be drawn and their limitations. The level corresponds to that of a Master's or PhD student. Equations and assumptions are stated, without long derivations.
* **Examples** use realistic values for massive stars and show the typical use of the function. Particular cases and input checks (rejected inputs, warnings of invalid values) are not shown in the tutorials. Instead, they are documented in the *Notes* of the docstrings and in the README. Every number quoted in an *Interpretation* block must agree with the output of the executed notebook.
* **Explanatory figures** made in the notebook with `matplotlib` (not produced by PANORAMA functions) are allowed when they clarify the physics (e.g. the error of the non-relativistic Doppler formula vs. velocity). They follow the figure conventions of PANORAMA (A&A single-column width, 3.46 in; axis labels with units in brackets), are shown inline and are not saved.
* **References:** the text cites references as *Author Year* (*Author et al. Year* for more than two authors), and the notebook ends with a `## References` list in A&A format. Each entry of this list is followed by what it contributes and the section where it is cited. References are never invented. New references are verified before being added, and they are also added to the *References* of the module README.
* Code cells follow the code conventions of this document. Functions are imported from `panorama` in the imports cell, in alphabetical order with a comment indicating their group. Tutorials never call private functions, classes or methods.
* Figures are shown inline (`%matplotlib inline` in the imports cell). The plotting functions are called with `show=True`, or the figure is displayed with `IPython.display.display(fig)` before it is saved with `savefig_pkl`, which closes it. Figures that are not shown, or returned by functions already called with `show=True`, are closed with `plt.close(fig)`, so that they are not displayed again at the end of the cell.
* Input data are read from `Tutorials/data_and_results/<module>/data/`, and results are written to `Tutorials/data_and_results/<module>/results/` (paths relative to `Tutorials/`, the folder of the notebook). The results folders are created with `Path.mkdir(parents=True, exist_ok=True)`, whereas the data folders are distributed with the repository and are never created.
* Examples depending on internet or external services are wrapped in `try/except` and print `Skipped: ...` on failure without stopping the notebook.
* Notebooks cover every public function of the module and run from top to bottom (*Run All*) without user interaction. Interactive tools (e.g. `rmvspec` and `normspec` of `spec`) are run non-interactively by default; a flag in the first code cell (e.g. `INTERACTIVE = False`) selects the Qt backend (`%matplotlib qt`, with PyQt6 from the `tutorials` extra) to use them.
* Each example prints its results with tabs. Expected warnings are captured with `warnings.catch_warnings(record=True)` and only their message is printed, so that no internal paths of the library appear. Mock (invented) test data are described as *mock* in the notebook and in the README.
* **Sub- and superscripts** in Markdown cells are written in inline LaTeX (`$...$`), like the equations, so that Jupyter and GitHub render them: `$T_\mathrm{eff}$`, `$\Gamma_\mathrm{e}$`, `$\lambda_0$`, `$v_\infty$`, `$R_\odot$`, `$\log(L/L_\odot)$`, `$\mathrm{BJD_{TDB}}$`, `$10^{26}$ W`, `cm s$^{-2}$`, `log$_{10}$`, `CO$_2$`. Text subscripts are labels and go in `\mathrm{}`, whereas numbers and Greek letters do not. Exponents and subscripts longer than one character go in braces. Bare `_` and `^`, Unicode sub- and superscript characters and an attached solar symbol (`R☉`) are not used in the prose. Code names in backticks, code cells and printed outputs are not converted. The level-3 headings carry no LaTeX, because the **Tutorial:** links of the READMEs quote their text. Each Markdown cell must contain an even number of `$`.
* Before a notebook is committed, the kernel is restarted and the notebook is run with *Run All*, with the package installed from the repository (`pip install -e ".[tutorials]"`), so that the execution counts start at 1. It is then checked that the outputs contain no local paths or personal information, that the kernel metadata is generic (`"Python 3"`) and that no old files in `results/` alter the outputs.

<br>

### 2.16. Writing Style
The prose of the READMEs, docstrings and tutorial Markdown cells follows the style of an A&A paper. The rules apply to the wording only. The formats of Sects. 2.10, 2.14 and 2.15 remain unchanged.
* The style is formal, objective and precise, in US English. Ornamental or colloquial words (e.g. *powerful*, *simply*, *easily*, *very*, *just*, *note that*) are not used.
* Sentences are short and clear. Each sentence expresses one complete idea with an explicit subject–verb–object structure, without a telegraphic style.
* Logical connectors (e.g. *therefore*, *however*, *in contrast*, *thus*, *because*, *whereas*, *in addition*) are used only where they clarify the relation between ideas, not in every sentence.
* The text is concise: redundant and low-information expressions are removed, and parenthetical information is integrated into the sentence where possible.
* The present tense is used throughout. The past tense is used only for completed actions (e.g. a value revised by other authors) and for the entries of the *Versions* section of the main README. These entries may also use the release-note present (*Fixes ...*, *Adds ...*), consistently within each entry.
* A revision of the wording never adds or removes scientific content, assumptions or references. It never changes numbers, uncertainties, units, symbols, equations, code names, citations or URLs. Ambiguities of the original are preserved, and the length stays comparable. When rules conflict, the priority is scientific accuracy > logical cohesion > conciseness > stylistic polish.
* In docstrings, the first line remains a single imperative sentence, and the descriptions of parameters, returns and dictionary keys are complete short sentences. Table cells of the READMEs may be short noun phrases, as in the tables of a paper.

<br>

### 2.17. Checks
* No code formatter (e.g. `black`) is used, because it would undo the alignment of signatures, dictionaries and assignments.
* Before changes are delivered, every modified Python file must pass `python -m py_compile <file>.py`, and the corresponding tutorial notebook must be run from top to bottom (e.g. `NO_COLOR=1 jupyter nbconvert --to notebook --execute --inplace Tutorials/<module>_tutorial.ipynb`; `NO_COLOR=1` keeps the escape sequences of the colors out of the saved outputs, see [Section 2.18](#218-terminal-output)). When changes affect the API, the documented behavior or the internal structure, the module README and tutorial are updated in the same change, and the *Interpretation* blocks of the tutorial are checked against the new outputs.
* Before delivering, the whole file is checked against these conventions (layout, signatures, headers, naming, imports, quotes, alignment, validation, docstrings, READMEs, tutorials and writing style), not only the modified lines. This includes the sub- and superscripts: `<sub>`/`<sup>` in READMEs, inline LaTeX in tutorial Markdown cells and plain text in docstrings, comments and outputs, with every tag closed and an even number of `$` in each cell. Syntactic correctness, scientific validity and compatibility with PANORAMA take priority over purely aesthetic preferences.

<br>

### 2.18. Terminal Output
PANORAMA colors its own terminal output: its printed messages, its warnings and the last line of the tracebacks of its errors. The helpers are defined in `src/panorama/support/package/package_style.py`, and the hooks that display the warnings and errors are installed by the package `__init__.py` before the submodules are imported. The warnings and errors of other packages keep the format of Python and IPython.

* **Errors** are raised as usual (Sect. 2.9), and their messages never contain escape sequences. The last line of the traceback (type and message) of an error raised inside PANORAMA is shown in red. An error is raised inside PANORAMA when the innermost frame of its traceback belongs to a file of the package; an error raised inside another package (e.g. astropy) called by PANORAMA keeps its format. In Python sessions and scripts, the colors are added by `sys.excepthook`, and in IPython and Jupyter by the custom exception handler of IPython (`InteractiveShell.set_custom_exc`). If another tool has already set a custom handler, PANORAMA keeps it and issues a warning.
* **Warnings** always pass a PANORAMA category as the second argument of `warnings.warn`, imported in the `PANORAMA` sub-subsection of `MODULES & PACKAGES`:

  ```python
  warnings.warn(f"Object '{orig}' not found in SIMBAD.", _PanoramaUserWarning, stacklevel=2)
  ```

  In public functions, `stacklevel=2` points the warning to the line of the user. The helpers of `support/` use `stacklevel=_caller_stacklevel()` (`package_style.py`) instead, which counts the frames up to the first one outside the package, so that the warning points to the line of the user whatever the depth of the call chain. `_PanoramaUserWarning` (a subclass of `UserWarning`) is the default category, and `_PanoramaRuntimeWarning` (a subclass of `RuntimeWarning`) is used for runtime conditions (e.g. discarded non-finite points). They are displayed as `PANORAMA_UserWarning` and `PANORAMA_RuntimeWarning`, with the location dimmed and the message in yellow. Because they are subclasses, the filters on `UserWarning` / `RuntimeWarning` and `warnings.catch_warnings(record=True)` work as for any other warning. Code that selects the warnings of PANORAMA compares their category with `issubclass` or their module (`w.category.__module__`), never with `is UserWarning`.
* **Printed messages** are styled with `_style(text, kind)`, which returns the text unchanged when colors are disabled. Text padded for alignment (e.g. `f"{name:<25}"`) is padded before it is styled, so that the columns remain aligned. ANSI escape sequences are never written by hand. The kinds and their use are:

  | Kind | Style | Use |
  |---|---|---|
  | `'error'` / `'error_text'` | Bold red / red | Type and message of an error; errors caught and reported by the interactive tools |
  | `'warning'` / `'warning_text'` | Bold yellow / yellow | Label and message of a warning; actions that the interactive tools cannot perform |
  | `'title'` | Bold cyan | Titles, submodule headers and the prefixes `[rmvspec]` / `[normspec]` |
  | `'info'` | Cyan | Informative messages and instructions |
  | `'success'` | Green | Completed actions and written files |
  | `'header'` | Bold | Table headers, commands and function names |
  | `'key'` | Bold blue | Keys of the interactive tools |
  | `'note'` | Dim | Paths, separators and secondary hints |

  Numerical values in printed tables are not colored, so that they can be copied or redirected without escape sequences. The messages of the interactive tools are printed with `_tool_message(tool, text, kind)` (`support/spec/spec_support.py`), with the tool name as a prefix.
* **Activation.** Colors are written only to a terminal or to a Jupyter / IPython kernel, never to files or redirected output. They are disabled with the environment variables `NO_COLOR` (any non-empty value, [no-color.org](https://no-color.org)) or `PANORAMA_COLOR=0`, which are read at every message. Without colors, the errors are displayed exactly as without PANORAMA, and the warnings keep their PANORAMA label.
* **Tutorials** are executed with `NO_COLOR=1` (Sect. 2.17), so that the saved notebooks contain no escape sequences.
