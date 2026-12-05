"""
Internal helpers of the package initialization file ('panorama/__init__.py').
They detect the public functions of each submodule, expose them at the package
level, and activate and deactivate the development directory, whose modules
replace those of the package ('panorama.activate_dev' and
'panorama.deactivate_dev').

Conventions shared by every function in this module:
    - Functions are private (leading underscore). They are used only by
      'panorama/__init__.py' when the package is imported, and they are not
      exposed at the package level.
    - Public functions are the functions defined in a submodule whose names
      do not start with an underscore.
    - All functions validate their inputs before computing.
"""

from __future__ import annotations

# ==================================================================
# ============================== INIT ==============================
# ==================================================================

# ####################  DEVELOPMENT STATE  ####################
"""
- State of the development directory activated with 'panorama.activate_dev':
  the directory itself (None if no directory is active) and the pairs
  (package name, folder) whose folder was inserted in the '__path__' of the
  package. It is kept at module level, so that 'panorama.deactivate_dev'
  undoes exactly what the activation did
"""
_DEV_STATE = {
              'dev_dir'  : None,
              'inserted' : [],
             }




# =======================================================================
# ============================== DISCOVERY ==============================
# =======================================================================

# ==============================
def _get_public_functions(
                          module : ModuleType
    ) -> dict[str, FunctionType]:
    """
    Return the public functions defined in a module.

    ----------
    Parameters
    ----------
        module : ModuleType
            Module to inspect.

    -------
    Returns
    -------
        module_functions : dict[str, FunctionType]
            A dictionary keyed by function name, in alphabetical order; each
            value is the function object.

    ------
    Raises
    ------
        TypeError
            If 'module' is not a module.

    -----
    Notes
    -----
        - Functions whose names start with an underscore are private and are
          not included.

        - Functions imported into the namespace of the module from other
          modules are not included.
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PYTHON #####
    import inspect
    from types import ModuleType


    # ##### PANORAMA #####
    from ..units.units_support import _check_instance


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    module = _check_instance(module, "module", "Submodule", ModuleType, "a Python module")


    # ####################  COMPUTATION  ####################
    # inspect.getmembers returns the members sorted by name; only the functions defined in the module itself are kept
    module_functions = {name: obj for name, obj in inspect.getmembers(module, inspect.isfunction) if not name.startswith("_") and obj.__module__ == module.__name__}


    # ####################  OUTPUT  ####################
    return module_functions




# ==============================
def _public_functions(
                      package_name    : str,
                      submodule_names : list[str],
                      namespace       : dict[str, object],
                      reserved_names  : frozenset[str]
    ) -> dict[str, dict[str, FunctionType]]:
    """
    Import every detected submodule and expose its public functions directly at the package level.

    ----------
    Parameters
    ----------
        package_name : str
            Name of the package (e.g. 'panorama'), used to import its
            submodules.

        submodule_names : list[str]
            Names of the submodules to import (e.g. ['obs', 'spec']).

        namespace : dict[str, object]
            Namespace of the package (the globals() of its '__init__.py'),
            where the public functions are added.

        reserved_names : frozenset[str]
            Package-level names that must not be overwritten (e.g.
            'functions', 'submodules').

    -------
    Returns
    -------
        functions_by_module : dict[str, dict[str, FunctionType]]
            A dictionary keyed by submodule name; each value is a dictionary
            keyed by function name, whose values are the function objects.

    ------
    Raises
    ------
        TypeError
            If 'package_name' is not a string, 'submodule_names' is not a
            list of strings, 'namespace' is not a dictionary or
            'reserved_names' is not a frozenset of strings.

        ValueError
            If 'package_name' is empty.

    -----
    Notes
    -----
        - This logic is kept in a function, rather than in a loop at module
          level, so that its loop variables stay local. Therefore, they never
          leak into the 'panorama' namespace as spurious public attributes.

        - If two submodules define a function with the same name, the one
          from the submodule that comes later alphabetically is kept, and a
          warning is issued.

        - Functions with reserved names are not exposed at the package level,
          and a warning is issued. These functions remain available as
          'panorama.<submodule>.<function>'.
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PYTHON #####
    import importlib
    import warnings


    # ##### PANORAMA #####
    from .package_style import _PanoramaUserWarning
    from ..units.units_support import _check_instance, _check_string


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    package_name = _check_string(package_name, "package_name", "Package name")
    #
    if not isinstance(submodule_names, list) or not all(isinstance(name, str) for name in submodule_names):
        raise TypeError(f"Submodule names 'submodule_names' must be a list of strings. Got {type(submodule_names).__name__}.")
    #
    namespace = _check_instance(namespace, "namespace", "Package namespace", dict, "a dictionary (the globals() of the package)")
    #
    if not isinstance(reserved_names, frozenset) or not all(isinstance(name, str) for name in reserved_names):
        raise TypeError(f"Reserved names 'reserved_names' must be a frozenset of strings. Got {type(reserved_names).__name__}.")


    # ##########  DICTIONARY  ##########
    functions_by_module = {}  # Filled with one entry per submodule (keys are the submodule names)


    # ####################  COMPUTATION  ####################
    origin = {}  # Submodule that each exposed name comes from (to detect duplicated names)

    for submodule in submodule_names:  # Alphabetical order: on duplicated names, the last submodule wins
        module           = importlib.import_module(f"{package_name}.{submodule}")  # E.g. 'panorama.obs'
        module_functions = _get_public_functions(module)

        for function_name, function in module_functions.items():


            # ##### RESERVED NAMES #####
            if function_name in reserved_names:
                warnings.warn(
                              f"'{package_name}.{submodule}.{function_name}' is not exposed at package level because "
                              f"'{function_name}' is reserved. Use '{package_name}.{submodule}.{function_name}' instead.",
                              _PanoramaUserWarning,
                              stacklevel=2
                             )
                continue


            # ##### DUPLICATED NAMES #####
            if function_name in origin:
                warnings.warn(
                              f"Function name '{function_name}' is defined in both '{package_name}.{origin[function_name]}' and "
                              f"'{package_name}.{submodule}'; '{package_name}.{function_name}' now refers to the one in '{package_name}.{submodule}'.",
                              _PanoramaUserWarning,
                              stacklevel=2
                             )


            # ##### EXPOSE #####
            namespace[function_name] = function  # Available as 'panorama.<function>'
            origin[function_name]    = submodule

        functions_by_module[submodule] = {name: func for name, func in module_functions.items() if name not in reserved_names}  # Listed by 'panorama.functions'


    # ####################  OUTPUT  ####################
    return functions_by_module




# =========================================================================
# ============================== DEVELOPMENT ==============================
# =========================================================================

# ==============================
def _activate_dev_overlay(
                          package_name : str,
                          dev_dir      : str | Path
    ) -> dict[str, list]:
    """
    Place the modules of a development directory in front of the modules of the package with the same relative path.

    ----------
    Parameters
    ----------
        package_name : str
            Name of the package (e.g. 'panorama').

        dev_dir : str | Path
            Development directory, with the same layout as the package
            directory 'src/panorama/' (e.g. 'Dev/spec.py' replaces
            'src/panorama/spec.py').

    -------
    Returns
    -------
        results_dict : dict[str, list]
            A dictionary containing the following key-value pairs:
                - 'new_modules' : list[str]
                    Full names of the modules of 'dev_dir' without an
                    equivalent in the package (e.g. 'panorama.sii'), in
                    alphabetical order.

                - 'modified_modules' : list[str]
                    Full names of the modules of 'dev_dir' that replace a
                    module of the package (e.g. 'panorama.spec'), in
                    alphabetical order.

                - 'ignored_files' : list[Path]
                    Python files of 'dev_dir' that are not placed in front of
                    the package (files of 'support/package/' and files in
                    folders whose names are not valid module names).

                - 'failed_modules' : list[str]
                    Full names of the top-level modules of 'dev_dir' that
                    raise an error when they are imported (e.g. a draft with
                    a syntax error). They are not included in
                    'new_modules' nor in 'modified_modules'.

    ------
    Raises
    ------
        TypeError
            If 'package_name' is not a string or 'dev_dir' is not a path.

        ValueError
            If 'package_name' is empty, or 'dev_dir' is the package directory
            itself.

        FileNotFoundError
            If 'dev_dir' does not exist.

        NotADirectoryError
            If 'dev_dir' is not a directory.

        PermissionError
            If 'dev_dir' cannot be read.

    -----
    Notes
    -----
        1. OVERLAY
            - Each folder of 'dev_dir' with an equivalent package (e.g.
              'Dev/support/spec/' for 'panorama.support.spec') is inserted at
              the start of the '__path__' of that package. Therefore, Python
              searches 'dev_dir' first and the package afterwards.

            - A file of 'dev_dir' replaces the whole file of the package with
              the same relative path. Files absent from 'dev_dir' are
              imported from the package.

            - A folder of 'dev_dir' without an equivalent package (e.g. a new
              'Dev/support/sii/') is imported as a namespace package through
              its parent, so that it needs no '__init__.py'.

            - The files '__init__.py' of 'dev_dir' are ignored, because the
              package keeps its own '__init__.py' files.

        2. IMPORT CHECK
            - Each top-level module of 'dev_dir' (e.g. 'Dev/spec.py') is
              imported once. If the import raises an error, a warning reports
              it and the module is skipped: a new module is not added to the
              package, and a modified module keeps the version that was
              imported before the call. Therefore, a single draft cannot stop
              the activation of the other files.

            - Top-level modules whose names start with an underscore (e.g.
              'Dev/_draft.py') are private. They are not imported by this
              function, as the private modules of 'src/panorama/' are not
              imported by the package.

            - The modules of 'support/' are imported later, when a function
              uses them. Their errors are raised at that moment.

        3. RELOADING
            - The modules of 'dev_dir' that are already imported are removed
              from sys.modules, and their cached bytecode ('__pycache__') is
              deleted, so that the next import reads the source files again.
              Therefore, a second call reloads the files edited after the
              first one.

            - Names imported before the call (e.g. 'from panorama.spec import
              normspec') keep pointing to the former objects.

        4. LIMITATIONS
            - The activated directory and the folders inserted in each
              '__path__' are stored in '_DEV_STATE', so that
              '_deactivate_dev_overlay' can undo the activation.

            - The files of 'support/package/' are ignored with a warning,
              because the warning categories and display hooks of
              'package_style.py' are installed once, when the package is
              imported.

            - Frames of the files of 'dev_dir' lie outside the package
              directory. Therefore, the last line of the tracebacks of their
              errors is not colored, and their warnings point to the line of
              'dev_dir' that issues them (see '_caller_stacklevel').
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PYTHON #####
    import importlib
    import importlib.util
    from pathlib import Path
    import sys
    import warnings


    # ##### PANORAMA #####
    from .package_style import _caller_stacklevel, _PanoramaUserWarning
    from ..prismas.prismas_support import _check_directory
    from ..units.units_support import _check_string


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    package_name = _check_string(package_name, "package_name", "Package name")
    #
    dev_dir = _check_directory(dev_dir, "dev_dir", "Development directory", "development directory").resolve()


    # ##########  DICTIONARY  ##########
    results_dict = {
                    'new_modules'      : [],
                    'modified_modules' : [],
                    'ignored_files'    : [],
                    'failed_modules'   : [],
                   }


    # ####################  PARAMETERS  ####################
    package      = importlib.import_module(package_name)
    package_root = Path(package.__file__).resolve().parent  # E.g. 'src/panorama/'
    if dev_dir == package_root:
        raise ValueError(f"Development directory 'dev_dir' must differ from the package directory. Got '{dev_dir}'.")
    skipped_parts = ("__pycache__", ".ipynb_checkpoints")  # Folders that never contain development modules
    excluded_part = ("support", "package")  # Package infrastructure, installed once on import


    # ####################  COMPUTATION  ####################
    # ##########  FOLDERS  ##########
    # Sorted paths list every parent folder before its subfolders
    folders = [dev_dir] + sorted(p for p in dev_dir.rglob("*") if p.is_dir() and not any(part in skipped_parts or part.startswith(".") for part in p.relative_to(dev_dir).parts))
    for folder in folders:
        rel_parts = folder.relative_to(dev_dir).parts
        if not all(part.isidentifier() for part in rel_parts) or rel_parts[:2] == excluded_part:
            continue
        if not (package_root.joinpath(*rel_parts) / "__init__.py").is_file():
            continue  # New folder: imported as a namespace package through its parent
        subpackage = importlib.import_module(".".join((package_name, *rel_parts)))
        if str(folder) not in subpackage.__path__:
            subpackage.__path__.insert(0, str(folder))  # 'dev_dir' is searched first
            _DEV_STATE['inserted'].append((subpackage.__name__, str(folder)))  # Removed by '_deactivate_dev_overlay'
    _DEV_STATE['dev_dir'] = dev_dir


    # ##########  MODULES  ##########
    new_modules      = []
    modified_modules = []
    ignored_files    = []
    previous_modules = {}  # Modules imported before the call, restored if their file of 'dev_dir' fails
    for file in sorted(dev_dir.rglob("*.py")):
        rel_parts = file.relative_to(dev_dir).with_suffix('').parts
        if any(part in skipped_parts or part.startswith(".") for part in rel_parts) or rel_parts[-1] == "__init__":
            continue
        if not all(part.isidentifier() for part in rel_parts) or rel_parts[:2] == excluded_part:
            ignored_files.append(file)
            continue
        module_name = ".".join((package_name, *rel_parts))  # E.g. 'panorama.support.spec.spec_support'
        previous_modules[module_name] = sys.modules.pop(module_name, None)  # The next import reads the file of 'dev_dir'
        Path(importlib.util.cache_from_source(str(file))).unlink(missing_ok=True)  # Edits within the same second and with the same size are not detected by the bytecode cache
        if package_root.joinpath(*rel_parts).with_suffix(".py").is_file():
            modified_modules.append(module_name)
        else:
            new_modules.append(module_name)
    importlib.invalidate_caches()  # Files created after a previous call are found


    # ##########  IMPORT CHECK  ##########
    failed_modules = []
    for module_name in new_modules + modified_modules:
        short_name = module_name[len(package_name) + 1:]  # E.g. 'spec' for 'panorama.spec'
        if "." in short_name or short_name.startswith("_"):
            continue  # Modules of 'support/' are imported when used; private modules are never imported
        try:
            importlib.import_module(module_name)
        except Exception as e:
            sys.modules.pop(module_name, None)
            previous = previous_modules.get(module_name)
            if previous is not None:
                sys.modules[module_name] = previous  # Version imported before the call
                setattr(package, short_name, previous)
                outcome = "the version imported before the call is kept"
            else:
                outcome = "the module is skipped"
            warnings.warn(
                          f"Development module '{short_name}.py' could not be imported ({type(e).__name__}: {e}); {outcome}.",
                          _PanoramaUserWarning,
                          stacklevel=_caller_stacklevel()
                         )
            failed_modules.append(module_name)
    new_modules      = [name for name in new_modules if name not in failed_modules]
    modified_modules = [name for name in modified_modules if name not in failed_modules]


    # ##########  WARNINGS  ##########
    excluded_files = [file for file in ignored_files if file.relative_to(dev_dir).parts[:2] == excluded_part]
    if excluded_files:
        warnings.warn(
                      f"Files of 'support/package/' are not overlaid, because the package infrastructure is installed once on import: "
                      f"{', '.join(str(file.relative_to(dev_dir)) for file in excluded_files)}.",
                      _PanoramaUserWarning,
                      stacklevel=_caller_stacklevel()
                     )


    # ####################  OUTPUT  ####################
    # ##########  RESULTS  ##########
    results_dict.update({
                         'new_modules'      : new_modules,
                         'modified_modules' : modified_modules,
                         'ignored_files'    : ignored_files,
                         'failed_modules'   : failed_modules,
                        })
    return results_dict





# ==============================
def _deactivate_dev_overlay(
                            package_name : str
    ) -> dict[str, object]:
    """
    Remove the development directory activated by '_activate_dev_overlay' from the package and unload its modules.

    ----------
    Parameters
    ----------
        package_name : str
            Name of the package (e.g. 'panorama').

    -------
    Returns
    -------
        results_dict : dict[str, object]
            A dictionary containing the following key-value pairs:
                - 'dev_dir' : Path | None
                    Development directory that was active, or None if no
                    directory was active (nothing is changed then).

                - 'unloaded_modules' : list[str]
                    Full names of the modules of 'dev_dir' removed from
                    sys.modules (e.g. 'panorama.sii'), in alphabetical order.

    ------
    Raises
    ------
        TypeError
            If 'package_name' is not a string.

        ValueError
            If 'package_name' is empty.

    -----
    Notes
    -----
        - The folders of 'dev_dir' are removed from the '__path__' of the
          packages where '_activate_dev_overlay' inserted them (see
          '_DEV_STATE').

        - A module is unloaded if its file lies in 'dev_dir', or if it is a
          namespace package whose folders all lie in 'dev_dir' (e.g. a new
          'Dev/support/sii/'). It is also removed as an attribute of its
          parent package. The next import of a modified module reads the
          file of the package again.

        - The package namespace is not rebuilt here (see
          '_rebuild_namespace').
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PYTHON #####
    import importlib
    from pathlib import Path
    import sys


    # ##### PANORAMA #####
    from ..units.units_support import _check_string


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    package_name = _check_string(package_name, "package_name", "Package name")


    # ##########  DICTIONARY  ##########
    results_dict = {
                    'dev_dir'          : None,
                    'unloaded_modules' : [],
                   }


    # ####################  PARAMETERS  ####################
    dev_dir = _DEV_STATE['dev_dir']  # None if no directory is active


    # ####################  COMPUTATION  ####################
    unloaded_modules = []
    if dev_dir is not None:


        # ##########  FOLDERS  ##########
        for subpackage_name, folder in _DEV_STATE['inserted']:
            subpackage = sys.modules.get(subpackage_name)
            if subpackage is not None and folder in subpackage.__path__:
                subpackage.__path__.remove(folder)


        # ##########  MODULES  ##########
        for module_name, module in sorted(sys.modules.items()):
            if not module_name.startswith(package_name + "."):
                continue
            module_file  = getattr(module, '__file__', None)
            module_paths = list(getattr(module, '__path__', None) or [])
            if module_file is not None:
                in_dev_dir = Path(module_file).resolve().is_relative_to(dev_dir)
            else:  # Namespace package (e.g. a new 'Dev/support/sii/')
                in_dev_dir = bool(module_paths) and all(Path(path).resolve().is_relative_to(dev_dir) for path in module_paths)
            if not in_dev_dir:
                continue
            del sys.modules[module_name]
            parent_name, _, child_name = module_name.rpartition(".")
            parent = sys.modules.get(parent_name)
            if parent is not None and getattr(parent, child_name, None) is module:
                delattr(parent, child_name)  # E.g. 'panorama.sii'
            unloaded_modules.append(module_name)
        importlib.invalidate_caches()


        # ##########  STATE  ##########
        _DEV_STATE['dev_dir'] = None
        _DEV_STATE['inserted'].clear()


    # ####################  OUTPUT  ####################
    # ##########  RESULTS  ##########
    results_dict.update({
                         'dev_dir'          : dev_dir,
                         'unloaded_modules' : unloaded_modules,
                        })
    return results_dict




# ==============================
def _rebuild_namespace(
                       package_name        : str,
                       namespace           : dict[str, object],
                       excluded_submodules : frozenset[str],
                       reserved_names      : frozenset[str],
                       utility_names       : tuple[str, ...],
                       skipped_submodules  : frozenset[str] = frozenset()
    ) -> None:
    """
    Detect the submodules of the package again and rebuild its namespace, as on import.

    ----------
    Parameters
    ----------
        package_name : str
            Name of the package (e.g. 'panorama').

        namespace : dict[str, object]
            Namespace of the package (the globals() of its '__init__.py'). It
            must contain '__path__' and 'public_functions'.

        excluded_submodules : frozenset[str]
            Submodules that are never imported automatically.

        reserved_names : frozenset[str]
            Package-level names that must not be overwritten (e.g.
            'functions', 'submodules').

        utility_names : tuple[str, ...]
            Package-level utilities included in '__all__' (e.g.
            'functions').

        skipped_submodules : frozenset[str], optional
            Submodules of the development directory that failed to import and
            have no former version (see '_activate_dev_overlay'). Default is
            an empty frozenset.

    -------
    Returns
    -------
        None
            The keys 'submodules', '_functions_by_module', 'public_functions'
            and '__all__' of 'namespace' are updated, the public functions
            are added to it, and the functions that no longer exist are
            removed from it.

    ------
    Raises
    ------
        TypeError
            If any input has the wrong type.

        ValueError
            If 'package_name' is empty, or 'namespace' lacks '__path__' or
            'public_functions'.

    -----
    Notes
    -----
        - The submodules and public functions are detected as in
          'panorama/__init__.py' (see '_public_functions'). After
          '_activate_dev_overlay', '__path__' also contains the development
          directory, so that its modules are detected; after
          '_deactivate_dev_overlay', they are no longer detected.
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PYTHON #####
    import pkgutil


    # ##### PANORAMA #####
    from ..units.units_support import _check_instance, _check_string


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    package_name = _check_string(package_name, "package_name", "Package name")
    #
    namespace = _check_instance(namespace, "namespace", "Package namespace", dict, "a dictionary (the globals() of the package)")
    missing_keys = [key for key in ('__path__', 'public_functions') if key not in namespace]
    if missing_keys:
        raise ValueError(f"Package namespace 'namespace' must contain the keys '__path__' and 'public_functions'. Got missing {missing_keys}.")
    #
    for arg_name, arg_value, label in (("excluded_submodules", excluded_submodules, "Excluded submodules"),
                                       ("reserved_names", reserved_names, "Reserved names"),
                                       ("skipped_submodules", skipped_submodules, "Skipped submodules")):
        arg_value = _check_instance(arg_value, arg_name, label, frozenset, "a frozenset of strings")
        if not all(isinstance(name, str) for name in arg_value):
            raise TypeError(f"{label} '{arg_name}' must be a frozenset of strings. Got a frozenset with non-string elements.")
    #
    utility_names = _check_instance(utility_names, "utility_names", "Package-level utilities", tuple, "a tuple of strings")
    if not all(isinstance(name, str) for name in utility_names):
        raise TypeError("Package-level utilities 'utility_names' must be a tuple of strings. Got a tuple with non-string elements.")


    # ####################  COMPUTATION  ####################
    former_functions    = set(namespace['public_functions'])
    submodules          = sorted(name for _, name, is_pkg in pkgutil.iter_modules(namespace['__path__']) if not is_pkg and name.isidentifier() and not name.startswith("_") and name not in excluded_submodules | skipped_submodules)
    functions_by_module = _public_functions(package_name, submodules, namespace, reserved_names)  # Also adds every public function to 'namespace'
    public_functions    = sorted({name for funcs in functions_by_module.values() for name in funcs} - reserved_names)
    for name in former_functions - set(public_functions):  # Functions that no longer exist (e.g. removed from a modified module)
        namespace.pop(name, None)


    # ####################  OUTPUT  ####################
    namespace.update({
                      'submodules'           : submodules,
                      '_functions_by_module' : functions_by_module,
                      'public_functions'     : public_functions,
                      '__all__'              : [*public_functions, *utility_names, "__version__"],
                     })
