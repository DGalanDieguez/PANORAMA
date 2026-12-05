"""
PANORAMA: Package for the ANalysis Of RApidly rotating MAssive stars.

Every public function defined in the top-level submodules of the package is
exposed directly at the package level (e.g. 'panorama.visibility' for
'panorama.obs.visibility'). The command 'panorama.functions()' lists these
functions, grouped by submodule.

Conventions shared by every function in this module:
    - Functions whose names start with an underscore are private and are not
      exposed at the package level. The private helpers that build the
      namespace are defined in 'support/package/package_support.py'.
    - Submodules are detected automatically. Therefore, adding a new public
      module to 'src/panorama/' is sufficient to expose its functions.
    - The startup message can be silenced with the environment variable
      PANORAMA_QUIET=1.
    - The messages printed by PANORAMA, its warnings and the last line of the
      tracebacks of its errors are colored in a terminal and in Jupyter. The
      environment variables NO_COLOR (any non-empty value) and
      PANORAMA_COLOR=0 disable the colors. The styling helpers are defined in
      'support/package/package_style.py'.
    - The command 'panorama.activate_dev()' places the modules of the local
      development folder 'Dev/' in front of those of the package, and
      'panorama.deactivate_dev()' removes them. Until the folder is activated,
      'Dev/' is ignored.
"""

from __future__ import annotations

# ==================================================================
# ============================== INIT ==============================
# ==================================================================

# ####################  MODULES & PACKAGES  ####################
"""
- The package namespace (version, submodules and startup message) is built
  outside any function when 'panorama' is imported. Therefore, these imports
  are needed at module level
- The private helpers that detect and expose the public functions are defined
  in 'support/package/package_support.py', and those that style the terminal
  output in 'support/package/package_style.py', because no private function
  is defined in the files of 'src/panorama/'
"""

# ##### PYTHON #####
from importlib.metadata import PackageNotFoundError, version
import os
import pkgutil


# ##### PANORAMA #####
from .support.package.package_style import _install_style_hooks, _style
from .support.package.package_support import _public_functions


# ####################  PACKAGE METADATA  ####################
"""
- The version is defined only once, in 'pyproject.toml', and it is read from
  the installed package metadata. If PANORAMA is imported without being
  installed (e.g. directly from 'src/'), a placeholder version is used
  instead
"""
try:
    __version__ = version("panorama")
except PackageNotFoundError:
    __version__ = "0.0.0+unknown"

__author__  = "D. Galán-Diéguez"
__license__ = "LicenseRef-MIT-Citation"  # MIT License with an additional citation clause (see LICENSE)


# ####################  CONFIGURATION  ####################
"""
- Submodules that are never imported automatically, the environment variable
  that silences the startup message, the package-level utilities defined in
  this file, and the package-level names that must not be overwritten
"""
_EXCLUDED_SUBMODULES = frozenset()
_QUIET_ENV_VARIABLE  = "PANORAMA_QUIET"  # Set to "1" to silence the startup message
_UTILITY_FUNCTIONS   = ("activate_dev", "deactivate_dev", "functions")  # Package-level utilities defined in this file
_RESERVED_NAMES      = frozenset({*_UTILITY_FUNCTIONS, 'submodules'})


# ####################  TERMINAL STYLE  ####################
"""
- The hooks that display the warnings and errors of PANORAMA with their labels
  and colors are installed before the submodules are imported, so that the
  warnings issued during the import are also styled
"""
_install_style_hooks()




# ===================================================================
# ============================== UTILS ==============================
# ===================================================================

# ==============================
def functions(
              module : str | None = None
    ) -> None:
    """
    Print the public functions available in PANORAMA, grouped by submodule.

    ----------
    Parameters
    ----------
        module : str | None, optional
            Restrict the listing to a single submodule (e.g. "units").
            Default is None (all submodules are listed).

    -------
    Returns
    -------
        None
            The function names and the first line of their docstrings are
            printed to the standard output.

    ------
    Raises
    ------
        TypeError
            If 'module' is not a string.

        ValueError
            If 'module' is not one of the available submodules.

    -----
    Notes
    -----
        - Example:
            >>> import panorama
            >>> panorama.functions("obs")
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PYTHON #####
    import inspect


    # ##### PANORAMA #####
    from .support.package.package_style import _style
    from .support.units.units_support import _check_string


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    if module is not None:
        module = _check_string(module, "module", "Submodule name")
        if module not in _functions_by_module:
            raise ValueError(f"Submodule name 'module' must be one of {submodules}. Got '{module}'.")


    # ####################  PARAMETERS  ####################
    selected = [module] if module is not None else submodules  # Requested submodule or all available ones


    # ####################  OUTPUT  ####################
    for i, submodule in enumerate(selected):
        leading_blank_lines = "\n\n" if i != 0 else ''
        print(f"{leading_blank_lines}   {_style('-' * (len(submodule) + 10), 'title')}")
        print(f"   {_style(f'{submodule} SUBMODULE', 'title')}")
        print(f"   {_style('-' * (len(submodule) + 10), 'title')}")

        for function_name, function in _functions_by_module[submodule].items():
            docstring  = inspect.getdoc(function)
            first_line = docstring.strip().splitlines()[0] if docstring else ''  # First line of the docstring
            print(f"\t{_style(f'{function_name:<25}', 'header')} {first_line}")  # Padded before styling, so that the columns stay aligned
    print()





# ==============================
def activate_dev(
                 dev_dir : str | Path | None = None
    ) -> None:
    """
    Activate the development directory, so that its modules replace those of PANORAMA with the same relative path.

    ----------
    Parameters
    ----------
        dev_dir : str | Path | None, optional
            Development directory, with the same layout as 'src/panorama/'
            (e.g. 'Dev/spec.py' replaces 'src/panorama/spec.py', and
            'Dev/support/spec/spec_support.py' replaces
            'src/panorama/support/spec/spec_support.py'). Default is None
            (the folder 'Dev/' at the root of the repository, which requires
            an editable installation).

    -------
    Returns
    -------
        None
            The modules of 'dev_dir' are placed in front of those of the
            package, the package namespace is rebuilt, and a summary of the
            new and modified modules is printed to the standard output.

    ------
    Raises
    ------
        TypeError
            If 'dev_dir' is not a path.

        ValueError
            If 'dev_dir' is the package directory itself.

        FileNotFoundError
            If 'dev_dir' does not exist (e.g. the default folder of a
            non-editable installation).

        NotADirectoryError
            If 'dev_dir' is not a directory.

        PermissionError
            If 'dev_dir' cannot be read.

    -----
    Notes
    -----
        1. USE
            - Until this function is called, PANORAMA ignores 'dev_dir'. The
              directory stays active until 'deactivate_dev' is called or the
              Python session (or the Jupyter kernel) is restarted.

            - The function must be called right after 'import panorama'.
              Names imported before the call (e.g. 'from panorama import
              normspec') keep pointing to the functions of 'src/panorama/'.

            - A second call reloads the files of 'dev_dir' edited after the
              first one, without restarting the session. A call with another
              directory first deactivates the active one.

        2. DEVELOPMENT DIRECTORY
            - A file of 'dev_dir' replaces the whole file of the package.
              Therefore, an existing file is copied completely to 'dev_dir'
              before it is modified.

            - New modules and new 'support/<module>/' folders need no
              '__init__.py'. The files '__init__.py' of 'dev_dir' are ignored.

            - The relative imports of 'dev_dir' are identical to those of
              'src/panorama/'. Therefore, its files are copied to the same
              relative path of 'src/panorama/' without modification.

            - The files of 'support/package/' are ignored with a warning (see
              '_activate_dev_overlay').

            - A top-level file of 'dev_dir' that cannot be imported (e.g. a
              draft) is reported with a warning and skipped, and the other
              files are activated. Files whose names start with an
              underscore (e.g. 'Dev/_draft.py') are never imported, so that
              they can hold drafts.

        3. NAMESPACE
            - The public functions of the new and modified top-level modules
              are exposed as 'panorama.<function>', and 'panorama.functions()'
              lists them. Functions removed from a modified module are
              removed from the namespace.

        - Example:
            >>> import panorama
            >>> panorama.activate_dev()
            >>> from panorama import normspec  # Version of 'Dev/spec.py'
            >>> panorama.deactivate_dev()
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PYTHON #####
    from pathlib import Path
    import sys


    # ##### PANORAMA #####
    from .support.package.package_style import _style
    from .support.package.package_support import _activate_dev_overlay, _deactivate_dev_overlay, _DEV_STATE, _rebuild_namespace
    from .support.prismas.prismas_support import _check_directory


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    if dev_dir is None:  # 'src/panorama/__init__.py' -> repository root
        dev_dir = Path(__file__).resolve().parents[2] / "Dev"
    dev_dir = _check_directory(dev_dir, "dev_dir", "Development directory", "development directory").resolve()


    # ####################  COMPUTATION  ####################
    # ##########  FORMER DIRECTORY  ##########
    if _DEV_STATE['dev_dir'] is not None and _DEV_STATE['dev_dir'] != dev_dir:
        _deactivate_dev_overlay(__name__)  # Only one development directory is active at a time


    # ##########  OVERLAY  ##########
    overlay = _activate_dev_overlay(__name__, dev_dir)


    # ##########  NAMESPACE  ##########
    # Rebuilt as on import, so that 'functions' and 'from panorama import *' include 'dev_dir'
    skipped_submodules = frozenset(name.split(".")[-1] for name in overlay['failed_modules'] if name not in sys.modules)  # Failed new modules (modified ones keep their former version)
    _rebuild_namespace(__name__, globals(), _EXCLUDED_SUBMODULES, _RESERVED_NAMES, _UTILITY_FUNCTIONS, skipped_submodules)


    # ####################  OUTPUT  ####################
    print(f"\t{_style('PANORAMA development directory activated...', 'title')}")
    print(f"\t\t- Directory: {_style(str(dev_dir), 'note')}")
    for label, key, kind in (("New modules", 'new_modules', 'success'), ("Modified modules", 'modified_modules', 'info')):
        print(f"\t\t- {label} ({len(overlay[key])}):")
        for module_name in overlay[key]:
            print(f"\t\t\t{_style(module_name, kind)}")
    if overlay['failed_modules']:
        print(f"\t\t- Modules that could not be imported ({len(overlay['failed_modules'])}, see the warnings above):")
        for module_name in overlay['failed_modules']:
            print(f"\t\t\t{_style(module_name, 'error_text')}")
    if overlay['ignored_files']:
        print(f"\t\t- Ignored files ({len(overlay['ignored_files'])}):")
        for file in overlay['ignored_files']:
            print(f"\t\t\t{_style(str(file.relative_to(dev_dir)), 'warning_text')}")
    print(f"\t\t- To reload the edited files, run {_style('panorama.activate_dev()', 'header')} again")
    print(f"\t\t- To deactivate the directory, run {_style('panorama.deactivate_dev()', 'header')}\n")




# ==============================
def deactivate_dev(
    ) -> None:
    """
    Deactivate the development directory, so that PANORAMA uses only the modules of 'src/panorama/' again.

    -------
    Returns
    -------
        None
            The modules of the development directory are unloaded, the
            package namespace is rebuilt, and a summary is printed to the
            standard output. If no directory is active, a message reports it
            and nothing is changed.

    -----
    Notes
    -----
        - The function undoes 'activate_dev' without restarting the Python
          session. The next import of a modified module reads its file of
          'src/panorama/' again, and the new modules of the development
          directory (e.g. 'panorama.sii') are no longer available.

        - Names imported while the directory was active (e.g. 'from panorama
          import normspec') keep pointing to the functions of the
          development directory. They must be imported again after the call.

        - Example:
            >>> import panorama
            >>> panorama.activate_dev()
            >>> panorama.deactivate_dev()
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PANORAMA #####
    from .support.package.package_style import _style
    from .support.package.package_support import _deactivate_dev_overlay, _rebuild_namespace


    # ####################  COMPUTATION  ####################
    # ##########  OVERLAY  ##########
    overlay = _deactivate_dev_overlay(__name__)


    # ##########  NAMESPACE  ##########
    if overlay['dev_dir'] is not None:
        _rebuild_namespace(__name__, globals(), _EXCLUDED_SUBMODULES, _RESERVED_NAMES, _UTILITY_FUNCTIONS)


    # ####################  OUTPUT  ####################
    if overlay['dev_dir'] is None:
        print(f"\t{_style('No PANORAMA development directory is active; nothing to deactivate.', 'info')}\n")
    else:
        print(f"\t{_style('PANORAMA development directory deactivated...', 'title')}")
        print(f"\t\t- Directory: {_style(str(overlay['dev_dir']), 'note')}")
        print(f"\t\t- Unloaded modules ({len(overlay['unloaded_modules'])}):")
        for module_name in overlay['unloaded_modules']:
            print(f"\t\t\t{_style(module_name, 'info')}")
        print(f"\t\t- PANORAMA now uses only {_style('src/panorama/', 'note')}. Import again the names imported while the directory was active\n")




# =======================================================================
# ============================== NAMESPACE ==============================
# =======================================================================

# ####################  SUBMODULES  ####################
"""
- Public, non-package submodules detected automatically
"""
submodules = sorted(name for _, name, is_pkg in pkgutil.iter_modules(__path__) if not is_pkg and not name.startswith("_") and name not in _EXCLUDED_SUBMODULES)


# ####################  PUBLIC API  ####################
"""
- Public functions exposed at the package level, and names available through
  'from panorama import *'
"""
_functions_by_module = _public_functions(__name__, submodules, globals(), _RESERVED_NAMES)  # Also adds every public function to this namespace
public_functions     = sorted({name for funcs in _functions_by_module.values() for name in funcs} - _RESERVED_NAMES)
__all__              = [*public_functions, *_UTILITY_FUNCTIONS, "__version__"]


# ####################  STARTUP MESSAGE  ####################
"""
- Printed once when the package is imported, unless PANORAMA_QUIET=1. The
  title is cyan, the commands are bold and the comments are dimmed
"""
if os.environ.get(_QUIET_ENV_VARIABLE, "0") != "1":
    print(
          f"\t{_style(f'PANORAMA v{__version__} loaded...', 'title')}\n"
          "\t\t- To see the available functions, run:\n"
          f"\t\t\t{_style('panorama.functions()', 'header')}          {_style('# Lists all functions, grouped by submodule', 'note')}\n"
          f"\t\t\t{_style('panorama.functions(' + repr('obs') + ')', 'header')}     {_style('# Lists the functions of a single submodule', 'note')}\n"
          "\t\t- To see the docstring of a specific function (e.g. 'visibility'), run:\n"
          f"\t\t\t{_style('help(panorama.visibility)', 'header')}\n"
          f"\t\t- To silence this message, set the environment variable {_style(f'{_QUIET_ENV_VARIABLE}=1', 'header')}\n"
         )
