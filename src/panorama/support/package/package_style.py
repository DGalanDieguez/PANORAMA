"""
Internal helpers that style the terminal output of PANORAMA. They color the
messages printed by the package, format the warnings issued by PANORAMA and
color the last line of the tracebacks of the errors raised by PANORAMA, both
in a terminal and in IPython / Jupyter.

Conventions shared by every function in this module:
    - Functions, classes and constants are private (leading underscore). They
      are used by the package '__init__.py' and by the public functions and
      helpers of the other modules, and they are not exposed at the package
      level.
    - Colors are ANSI escape sequences. They are written only to a terminal
      or to a Jupyter / IPython kernel, and they are disabled by the
      environment variables NO_COLOR (any non-empty value) and
      PANORAMA_COLOR=0.
    - Only the output of PANORAMA is styled. The warnings and errors of other
      packages keep the format of Python and IPython.
    - The texts of the messages are never modified. Colors are added only
      when a message is displayed. Therefore, str(e), the warnings recorded
      with warnings.catch_warnings(record=True) and the files written by
      PANORAMA contain no escape sequences.
    - All functions validate their inputs before computing. The hooks called
      by Python and IPython (warnings.showwarning, sys.excepthook and the
      custom exception handler of IPython) never raise exceptions. If styling
      fails, they fall back to the original display.
"""

from __future__ import annotations

# ==================================================================
# ============================== INIT ==============================
# ==================================================================

# ####################  ANSI STYLES  ####################
"""
- ANSI SGR (Select Graphic Rendition) codes of each kind of message. The
  final appearance of each color depends on the theme of the terminal
- '_ANSI_PATTERN' matches any SGR sequence, so that the colors of IPython
  are removed before the last line of a traceback is styled again
"""
_ANSI_STYLES  = {
                 'error'        : "1;31",  # Bold red: type of an error
                 'error_text'   : "31",  # Red: message of an error, and errors reported by the interactive tools
                 'warning'      : "1;33",  # Bold yellow: label of a warning
                 'warning_text' : "33",  # Yellow: message of a warning
                 'title'        : "1;36",  # Bold cyan: titles, submodule headers and tool prefixes
                 'info'         : "36",  # Cyan: informative messages
                 'success'      : "32",  # Green: completed actions and written files
                 'header'       : "1",  # Bold: table headers, commands and function names
                 'key'          : "1;34",  # Bold blue: keys of the interactive tools
                 'note'         : "2",  # Dim: paths, separators and secondary hints
                 'plain'        : '',  # No style
                }
_ANSI_RESET   = "\033[0m"
_ANSI_PATTERN = r"\x1b\[[0-9;]*m"


# ####################  ENVIRONMENT VARIABLES  ####################
"""
- Environment variables that disable the colors: NO_COLOR, with any
  non-empty value (https://no-color.org), and PANORAMA_COLOR, with the value
  '0'
"""
_NO_COLOR_ENV_VARIABLE = "NO_COLOR"
_COLOR_ENV_VARIABLE    = "PANORAMA_COLOR"




# ====================================================================
# ============================== STYLES ==============================
# ====================================================================

# ==============================
def _in_ipython_kernel(
    ) -> bool:
    """
    Check whether the code runs in a Jupyter / IPython kernel (e.g. JupyterLab, Jupyter Notebook or the notebooks of VS Code).

    -------
    Returns
    -------
        in_kernel : bool
            True if the active IPython shell is a kernel shell
            (ZMQInteractiveShell), and False otherwise, e.g. in a plain
            Python session, in a script or in the IPython terminal.

    -----
    Notes
    -----
        - IPython is imported only if it is already loaded, so that a plain
          Python session never imports it.

        - Kernels do not write to a terminal, so that 'isatty' is False for
          their output streams. Their frontends display the ANSI colors
          nevertheless, which requires this separate check.
    """

    # ####################  MODULES & PACKAGES  ####################
    import sys


    # ####################  COMPUTATION  ####################
    if "IPython" not in sys.modules:  # IPython is never imported here
        return False
    try:
        from IPython import get_ipython
        shell = get_ipython()  # None outside an IPython session
    except Exception:  # Broken or partial IPython installation
        return False


    # ####################  OUTPUT  ####################
    return shell is not None and type(shell).__name__ == "ZMQInteractiveShell"




# ==============================
def _color_enabled(
                   stream : object | None = None
    ) -> bool:
    """
    Check whether ANSI colors can be written to an output stream.

    ----------
    Parameters
    ----------
        stream : object | None, optional
            Output stream (a file-like object with a 'write' method), e.g.
            sys.stdout or sys.stderr. Default is None (sys.stdout).

    -------
    Returns
    -------
        enabled : bool
            True if colors are written to 'stream', and False otherwise.

    ------
    Raises
    ------
        TypeError
            If 'stream' has no callable 'write' method.

    -----
    Notes
    -----
        1. RULES
            - The rules are applied in this order:
                >>> 1. NO_COLOR set to any non-empty value : no colors (https://no-color.org).
                >>> 2. PANORAMA_COLOR set to '0'          : no colors.
                >>> 3. Jupyter / IPython kernel           : colors.
                >>> 4. Stream connected to a terminal     : colors ('isatty').
                >>> 5. Otherwise (file, pipe, log)        : no colors.

            - The environment variables are read at every call. Therefore, a
              change made during the session (e.g. with os.environ) applies to
              the next message.
    """

    # ####################  MODULES & PACKAGES  ####################
    import os
    import sys


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    if stream is not None and not callable(getattr(stream, "write", None)):
        raise TypeError(f"Output stream 'stream' must be a file-like object with a 'write' method, or None. Got {type(stream).__name__}.")


    # ####################  PARAMETERS  ####################
    stream = sys.stdout if stream is None else stream


    # ####################  COMPUTATION  ####################
    # ##########  ENVIRONMENT VARIABLES  ##########
    if os.environ.get(_NO_COLOR_ENV_VARIABLE, ''):  # Any non-empty value disables the colors
        return False
    elif os.environ.get(_COLOR_ENV_VARIABLE, '').strip() == "0":
        return False


    # ##########  KERNEL  ##########
    if _in_ipython_kernel():  # Kernel frontends display ANSI colors, although 'isatty' is False
        return True


    # ##########  TERMINAL  ##########
    try:
        is_terminal = bool(stream.isatty())
    except Exception:  # Streams without 'isatty' (e.g. some loggers) or already closed
        is_terminal = False


    # ####################  OUTPUT  ####################
    return is_terminal




# ==============================
def _style(
           text   : str,
           kind   : str,
           stream : object | None = None
    ) -> str:
    """
    Return a text with the ANSI style of a kind of message, or unchanged if colors are disabled.

    ----------
    Parameters
    ----------
        text : str
            Text to style. It may be empty.

        kind : str
            Kind of message, i.e. a key of '_ANSI_STYLES': 'error',
            'error_text', 'warning', 'warning_text', 'title', 'info',
            'success', 'header', 'key', 'note' or 'plain'.

        stream : object | None, optional
            Output stream where the text is written (see '_color_enabled').
            Default is None (sys.stdout).

    -------
    Returns
    -------
        styled : str
            The text between the SGR sequence of 'kind' and the reset
            sequence, or the text unchanged if colors are disabled for
            'stream', if the text is empty or if 'kind' is 'plain'.

    ------
    Raises
    ------
        TypeError
            If 'text' or 'kind' is not a string, or 'stream' has no callable
            'write' method.

        ValueError
            If 'kind' is not a key of '_ANSI_STYLES'.

    -----
    Notes
    -----
        - Text padded for alignment (e.g. f"{name:<25}") is styled after the
          padding. The escape sequences have no width, so that the columns
          remain aligned in the terminal.

        - Example:
            >>> print(_style("Model names written to :", "success"), output_file)
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PANORAMA #####
    from ..units.units_support import _check_string


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    text = _check_string(text, "text", "Text to style", allow_empty=True)
    #
    kind = _check_string(kind, "kind", "Message kind")
    if kind not in _ANSI_STYLES:
        raise ValueError(f"Message kind 'kind' must be one of {list(_ANSI_STYLES)}. Got '{kind}'.")
    #
    enabled = _color_enabled(stream)  # Also validates 'stream'


    # ####################  OUTPUT  ####################
    if not enabled or not text or not _ANSI_STYLES[kind]:
        return text
    return f"\033[{_ANSI_STYLES[kind]}m{text}{_ANSI_RESET}"




# ==============================
def _strip_style(
                 text : str
    ) -> str:
    """
    Remove the ANSI SGR sequences (colors and font styles) of a text.

    ----------
    Parameters
    ----------
        text : str
            Text that may contain SGR sequences.

    -------
    Returns
    -------
        plain : str
            The text without SGR sequences.

    ------
    Raises
    ------
        TypeError
            If 'text' is not a string.
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PYTHON #####
    import re


    # ##### PANORAMA #####
    from ..units.units_support import _check_string


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    text = _check_string(text, "text", "Styled text", allow_empty=True)


    # ####################  OUTPUT  ####################
    return re.sub(_ANSI_PATTERN, '', text)




# ======================================================================
# ============================== WARNINGS ==============================
# ======================================================================

# ==============================
class _PanoramaUserWarning(UserWarning):
    """
    Category of the warnings issued by PANORAMA that are not runtime warnings, displayed as 'PANORAMA_UserWarning'.

    -----
    Notes
    -----
        - The class inherits from UserWarning. Therefore, the filters set on
          UserWarning (e.g. warnings.simplefilter("ignore", UserWarning)) also
          apply to the warnings of PANORAMA.

        - The warnings of this category are displayed with the label of
          'LABEL', in yellow when colors are enabled (see '_format_warning').
    """

    # ####################  CONFIGURATION  ####################
    LABEL = "PANORAMA_UserWarning"  # Category name displayed with the message




# ==============================
class _PanoramaRuntimeWarning(RuntimeWarning):
    """
    Category of the runtime warnings issued by PANORAMA (e.g. discarded non-finite points), displayed as 'PANORAMA_RuntimeWarning'.

    -----
    Notes
    -----
        - The class inherits from RuntimeWarning. Therefore, the filters set
          on RuntimeWarning also apply to these warnings.

        - The warnings of this category are displayed with the label of
          'LABEL', in yellow when colors are enabled (see '_format_warning').
    """

    # ####################  CONFIGURATION  ####################
    LABEL = "PANORAMA_RuntimeWarning"  # Category name displayed with the message




# ==============================
def _format_warning(
                    message  : Warning | str,
                    category : type,
                    filename : str,
                    lineno   : int,
                    line     : str | None,
                    color    : bool
    ) -> str:
    """
    Format a PANORAMA warning as warnings.formatwarning does, with its PANORAMA label and, optionally, with colors.

    ----------
    Parameters
    ----------
        message : Warning | str
            Warning instance or message text.

        category : type
            Category of the warning: '_PanoramaUserWarning' or
            '_PanoramaRuntimeWarning' (or a subclass of them).

        filename : str
            File of the line that issued the warning (the caller of the
            PANORAMA function, as set by 'stacklevel').

        lineno : int
            Line number in 'filename' (non-negative).

        line : str | None
            Source line shown below the message. If None, it is read from
            'filename' with linecache.

        color : bool
            If True, the location is dimmed, the label is shown in bold
            yellow and the message in yellow.

    -------
    Returns
    -------
        text : str
            The formatted warning, ending with a newline:
                >>> /home/user/run.py:14: PANORAMA_UserWarning: Object 'HD_999999' not found in SIMBAD.
                >>>   res = querysimbad(["HD_91316", "HD_999999"])

    ------
    Raises
    ------
        TypeError
            If 'category' is not a PANORAMA warning category, 'filename' or
            'line' is not a string, 'lineno' is not an integer, or 'color' is
            not a boolean.

        ValueError
            If 'lineno' is negative.
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PYTHON #####
    import linecache


    # ##### PANORAMA #####
    from ..units.units_support import _check_bool, _check_integer, _check_string


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    if not (isinstance(category, type) and issubclass(category, (_PanoramaUserWarning, _PanoramaRuntimeWarning))):
        raise TypeError(f"Warning category 'category' must be _PanoramaUserWarning or _PanoramaRuntimeWarning. Got {category!r}.")
    #
    filename = _check_string(filename, "filename", "Warning file name", allow_empty=True)
    #
    lineno = _check_integer(lineno, "lineno", "Warning line number", constraint="non-negative")
    #
    line = _check_string(line, "line", "Warning source line", allow_empty=True, allow_none=True)
    #
    color = _check_bool(color, "color", "Color flag")


    # ####################  PARAMETERS  ####################
    if line is None:
        line = linecache.getline(filename, lineno)  # '' if the file cannot be read (e.g. interactive input)
    location = f"{filename}:{lineno}:"
    label    = f"{category.LABEL}:"
    text     = str(message)


    # ####################  COMPUTATION  ####################
    if color:  # Every part is styled separately, so that the reset of one style never cancels the next
        location = f"\033[{_ANSI_STYLES['note']}m{location}{_ANSI_RESET}"
        label    = f"\033[{_ANSI_STYLES['warning']}m{label}{_ANSI_RESET}"
        text     = f"\033[{_ANSI_STYLES['warning_text']}m{text}{_ANSI_RESET}"
    formatted = f"{location} {label} {text}\n"
    if line.strip():  # Same layout as warnings.formatwarning
        formatted += f"  {line.strip()}\n"


    # ####################  OUTPUT  ####################
    return formatted




# ==============================
def _caller_stacklevel(
    ) -> int:
    """
    Return the 'stacklevel' of warnings.warn that points a warning to the first frame outside the PANORAMA package.

    -------
    Returns
    -------
        stacklevel : int
            Number of frames between the function that calls warnings.warn
            (stacklevel = 1) and the first frame whose file is not in the
            'panorama' package. The value is 1 if every frame belongs to the
            package.

    -----
    Notes
    -----
        - The function is called in the argument list of warnings.warn, e.g.
          warnings.warn(message, _PanoramaUserWarning,
          stacklevel=_caller_stacklevel()). Frame 1 is therefore the function
          that issues the warning.

        - A fixed 'stacklevel' fails when the same helper is reached through
          call chains of different depth, e.g. the continuum fit of 'normspec'
          in batch mode and from its interactive window. With this function,
          the warning always points to the line of the user. In Matplotlib
          callbacks, it points to the first frame of Matplotlib.

        - The package directory is resolved with os.path.realpath, as in
          '_is_panorama_traceback', so that editable installations and
          symbolic links are recognized. Frames without an absolute file name
          (e.g. '<stdin>' or a Jupyter cell) lie outside the package.
    """

    # ####################  MODULES & PACKAGES  ####################
    import os
    import sys


    # ####################  PARAMETERS  ####################
    package_dir = os.path.realpath(os.path.join(os.path.dirname(__file__), "..", ".."))  # 'src/panorama' (support/package -> panorama)
    frame       = sys._getframe(1)  # Function that calls warnings.warn (stacklevel = 1)
    stacklevel  = 1


    # ####################  COMPUTATION  ####################
    while frame is not None:
        filename = frame.f_code.co_filename
        try:
            in_package = os.path.isabs(filename) and os.path.commonpath([os.path.realpath(filename), package_dir]) == package_dir
        except ValueError:  # Paths on different drives (Windows): outside the package
            in_package = False
        if not in_package:
            return stacklevel
        frame       = frame.f_back
        stacklevel += 1


    # ####################  OUTPUT  ####################
    return 1  # Every frame belongs to the package




# ====================================================================
# ============================== ERRORS ==============================
# ====================================================================

# ==============================
def _is_panorama_traceback(
                           tb : TracebackType | None
    ) -> bool:
    """
    Check whether an exception was raised inside PANORAMA, i.e. whether the last frame of its traceback belongs to a file of the package.

    ----------
    Parameters
    ----------
        tb : TracebackType | None
            Traceback of the exception, or None.

    -------
    Returns
    -------
        is_panorama : bool
            True if the innermost frame of 'tb' is in a file of the
            'panorama' package, and False otherwise (also for None).

    ------
    Raises
    ------
        TypeError
            If 'tb' is neither a traceback nor None.

    -----
    Notes
    -----
        - The innermost frame is the frame that raised the exception. Every
          'raise' of PANORAMA, including the 'RuntimeError(...) from e' that
          report external failures, is therefore recognized. An error raised
          inside another package (e.g. astropy) called by PANORAMA keeps the
          format of Python.

        - The package directory is resolved with os.path.realpath, so that
          editable installations and symbolic links are recognized.
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PYTHON #####
    import os
    from types import TracebackType


    # ##### PANORAMA #####
    from ..units.units_support import _check_instance


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    tb = _check_instance(tb, "tb", "Exception traceback", TracebackType, "a traceback object", allow_none=True)


    # ####################  PARAMETERS  ####################
    package_dir = os.path.realpath(os.path.join(os.path.dirname(__file__), "..", ".."))  # 'src/panorama' (support/package -> panorama)


    # ####################  COMPUTATION  ####################
    if tb is None:
        return False
    while tb.tb_next is not None:  # Innermost frame: where the exception was raised
        tb = tb.tb_next
    filename = os.path.realpath(tb.tb_frame.f_code.co_filename)


    # ####################  OUTPUT  ####################
    return os.path.commonpath([filename, package_dir]) == package_dir if os.path.isabs(filename) else False




# ==============================
def _format_exception_line(
                           text : str
    ) -> str:
    """
    Color the last line of a traceback, i.e. the type and the message of the exception.

    ----------
    Parameters
    ----------
        text : str
            Plain exception text, as returned by
            traceback.format_exception_only (e.g. "ValueError: Wavelength
            range 'wave_lim' must satisfy min < max. Got (5000, 4000).\\n").
            The message may span several lines.

    -------
    Returns
    -------
        styled : str
            The text with the exception type (up to the first ': ') in bold
            red and the message in red, line by line, with the same line
            breaks as 'text'.

    ------
    Raises
    ------
        TypeError
            If 'text' is not a string.

    -----
    Notes
    -----
        - The colors are always added. The callers check first whether colors
          are enabled ('_color_enabled').
    """

    # ####################  MODULES & PACKAGES  ####################
    # ##### PANORAMA #####
    from ..units.units_support import _check_string


    # ####################  INPUTS VALIDATION  ####################
    # ##########  VALUES  ##########
    text = _check_string(text, "text", "Exception text", allow_empty=True)


    # ####################  PARAMETERS  ####################
    error      = f"\033[{_ANSI_STYLES['error']}m"
    error_text = f"\033[{_ANSI_STYLES['error_text']}m"


    # ####################  COMPUTATION  ####################
    lines = text.splitlines(keepends=True)
    for i, line in enumerate(lines):
        content = line.rstrip("\n")
        ending  = line[len(content):]  # Line break kept as it is
        if not content:
            continue
        elif i == 0 and ": " in content:  # 'ValueError: message'
            head, tail = content.split(": ", 1)
            lines[i]   = f"{error}{head}:{_ANSI_RESET} {error_text}{tail}{_ANSI_RESET}{ending}"
        elif i == 0:  # Exception without message (e.g. 'KeyboardInterrupt')
            lines[i] = f"{error}{content}{_ANSI_RESET}{ending}"
        else:  # Continuation of a multi-line message or exception notes
            lines[i] = f"{error_text}{content}{_ANSI_RESET}{ending}"


    # ####################  OUTPUT  ####################
    return ''.join(lines)




# ===================================================================
# ============================== HOOKS ==============================
# ===================================================================

# ==============================
class _StyleHooks:
    """
    Hooks that display the warnings and errors of PANORAMA with their labels and colors, and delegate every other warning and error to the original display.

    -----
    Notes
    -----
        1. HOOKS
            - '_showwarning' replaces warnings.showwarning. It formats the
              warnings of the PANORAMA categories with '_format_warning' and
              passes every other warning to the previous warnings.showwarning.
              The warnings recorded with warnings.catch_warnings(record=True)
              are not affected, because this context manager replaces
              warnings.showwarning while it is active.

            - '_excepthook' replaces sys.excepthook in Python sessions and
              scripts. It colors the last line of the tracebacks of the
              errors raised inside PANORAMA and passes every other error to
              the previous sys.excepthook.

            - '_ipython_handler' is the custom exception handler of IPython
              (InteractiveShell.set_custom_exc), because IPython and Jupyter
              do not use sys.excepthook. It colors the last line of the
              traceback built by IPython for the errors raised inside
              PANORAMA, and shows every other error with
              InteractiveShell.showtraceback, as IPython does by default.

        2. SAFETY
            - The hooks never raise exceptions. If styling fails, the warning
              or the error is shown with the original display.

            - When colors are disabled (see '_color_enabled'), the errors are
              shown exactly as without PANORAMA, and the warnings keep only
              their PANORAMA label.

        3. IPYTHON
            - '_ipython_handler' calls InteractiveShell._showtraceback, the
              method that IPython documents for subclasses that display
              tracebacks elsewhere (e.g. the Jupyter kernel). It was checked
              with IPython 9.19 and ipykernel 7.
    """

    # ####################  INIT  ####################
    def __init__(
                 self
        ) -> None:
        """
        Store the original warnings.showwarning and sys.excepthook, to which the hooks delegate.

        -------
        Returns
        -------
            None
                The original hooks are stored as attributes.
        """

        # ##########  MODULES & PACKAGES  ##########
        import sys
        import warnings


        # ##########  PARAMETERS  ##########
        self.showwarning = warnings.showwarning  # Original warning display
        self.excepthook  = sys.excepthook  # Original error display (Python sessions and scripts)


    # ####################  HOOKS  ####################
    def _showwarning(
                     self,
                     message  : Warning | str,
                     category : type,
                     filename : str,
                     lineno   : int,
                     file     : TextIO | None = None,
                     line     : str | None = None
        ) -> None:
        """
        Display a warning: PANORAMA warnings with their label and colors, and any other warning with the original display.

        ----------
        Parameters
        ----------
            message : Warning | str
                Warning instance or message text.

            category : type
                Category of the warning.

            filename : str
                File of the line that issued the warning.

            lineno : int
                Line number in 'filename'.

            file : TextIO | None, optional
                Output stream. Default is None (sys.stderr).

            line : str | None, optional
                Source line shown below the message. Default is None (read
                from 'filename').

        -------
        Returns
        -------
            None
                The warning is written to 'file'.

        -----
        Notes
        -----
            - The signature is that of warnings.showwarning, which Python
              calls with these arguments.
        """

        # ##########  MODULES & PACKAGES  ##########
        import sys


        # ##########  OUTPUT  ##########
        # ##### OPTION 1: WARNING OF ANOTHER PACKAGE #####
        if not (isinstance(category, type) and issubclass(category, (_PanoramaUserWarning, _PanoramaRuntimeWarning))):
            self.showwarning(message, category, filename, lineno, file, line)
            return


        # ##### OPTION 2: PANORAMA WARNING #####
        stream = sys.stderr if file is None else file
        if stream is None:  # No output stream (e.g. pythonw)
            return
        try:
            stream.write(_format_warning(message, category, str(filename), int(lineno), line, _color_enabled(stream)))
        except Exception:  # Never raise from the hook: original display instead
            try:
                self.showwarning(message, category, filename, lineno, file, line)
            except Exception:
                pass
    #
    def _excepthook(
                    self,
                    exc_type  : type,
                    exc_value : BaseException,
                    exc_tb    : TracebackType | None
        ) -> None:
        """
        Display an uncaught error in a Python session or script, with the last line in red if it was raised inside PANORAMA.

        ----------
        Parameters
        ----------
            exc_type : type
                Class of the exception.

            exc_value : BaseException
                Exception instance.

            exc_tb : TracebackType | None
                Traceback of the exception.

        -------
        Returns
        -------
            None
                The traceback is written to sys.stderr.

        -----
        Notes
        -----
            - The signature is that of sys.excepthook, which Python calls
              with these arguments.

            - The traceback is built with traceback.format_exception, as in
              the default sys.excepthook. Only its last block, given by
              traceback.format_exception_only, is colored.
        """

        # ##########  MODULES & PACKAGES  ##########
        import sys
        import traceback


        # ##########  OUTPUT  ##########
        try:
            # ##### OPTION 1: ERROR OF ANOTHER PACKAGE OR COLORS DISABLED #####
            if not (_is_panorama_traceback(exc_tb) and _color_enabled(sys.stderr)):
                self.excepthook(exc_type, exc_value, exc_tb)
                return


            # ##### OPTION 2: PANORAMA ERROR #####
            text = ''.join(traceback.format_exception(exc_type, exc_value, exc_tb))
            last = ''.join(traceback.format_exception_only(exc_type, exc_value))
            if text.endswith(last):  # Only the last block (type and message) is colored
                text = text[:-len(last)] + _format_exception_line(last)
            sys.stderr.write(text)
        except Exception:  # Never raise from the hook: original display instead
            self.excepthook(exc_type, exc_value, exc_tb)
    #
    def _ipython_handler(
                         self,
                         shell     : InteractiveShell,
                         etype     : type,
                         value     : BaseException,
                         tb        : TracebackType | None,
                         tb_offset : int | None = None
        ) -> None:
        """
        Display an error in IPython or Jupyter, with the last line in red if it was raised inside PANORAMA.

        ----------
        Parameters
        ----------
            shell : InteractiveShell
                Active IPython shell.

            etype : type
                Class of the exception.

            value : BaseException
                Exception instance.

            tb : TracebackType | None
                Traceback of the exception.

            tb_offset : int | None, optional
                Number of frames to skip at the start of the traceback, as
                given by IPython. Default is None.

        -------
        Returns
        -------
            None
                The traceback is displayed by the shell. IPython reads None
                as an empty list of lines (nothing else to display).

        -----
        Notes
        -----
            - The signature is that of the handlers of
              InteractiveShell.set_custom_exc, which IPython calls with these
              arguments.

            - Errors with a custom IPython rendering ('_render_traceback_')
              and exception groups are shown with the default display.
        """

        # ##########  MODULES & PACKAGES  ##########
        import builtins


        # ##########  PARAMETERS  ##########
        exception_groups = getattr(builtins, "BaseExceptionGroup", ())  # Python >= 3.11; an empty tuple matches nothing in Python 3.10


        # ##########  OUTPUT  ##########
        try:
            # ##### OPTION 1: DEFAULT DISPLAY #####
            if not _is_panorama_traceback(tb) or not _color_enabled() or hasattr(value, "_render_traceback_") or isinstance(value, exception_groups):
                shell.showtraceback(running_compiled_code=True)  # Same call as IPython without a custom handler
                return


            # ##### OPTION 2: PANORAMA ERROR #####
            stb     = shell.InteractiveTB.structured_traceback(etype, value, tb, tb_offset=tb_offset)  # Traceback lines built (and colored) by IPython
            stb[-1] = _format_exception_line(_strip_style(stb[-1]))  # Last line: type and message
            shell._showtraceback(etype, value, stb)
            if shell.call_pdb:  # '%pdb on': drop into the debugger, as IPython does
                shell.debugger(force=True)
        except Exception:  # Never raise from the hook: default display instead
            shell.showtraceback(running_compiled_code=True)




# ==============================
def _install_style_hooks(
    ) -> None:
    """
    Install the hooks that display the warnings and errors of PANORAMA with their labels and colors.

    -------
    Returns
    -------
        None
            warnings.showwarning is replaced, and either sys.excepthook (Python
            sessions and scripts) or the custom exception handler of IPython
            (IPython and Jupyter) is set.

    -----
    Notes
    -----
        1. INSTALLATION
            - The function is called once, by 'panorama/__init__.py', before
              the submodules are imported. Therefore, the warnings issued
              during the import are also styled.

            - A second call (e.g. after importlib.reload) changes nothing.

            - The hooks are installed even when colors are disabled. They then
              keep the original display of the errors and only add the
              PANORAMA label to the warnings (see '_StyleHooks').

        2. IPYTHON
            - IPython admits a single custom exception handler. If another
              tool has already set one, PANORAMA keeps it, does not install its
              own handler and issues a warning. The errors of PANORAMA are then
              shown without colors.
    """

    # ####################  MODULES & PACKAGES  ####################
    import sys
    import warnings


    # ####################  COMPUTATION  ####################
    # ##########  CHECKS  ##########
    if isinstance(getattr(warnings.showwarning, "__self__", None), _StyleHooks):  # Already installed
        return


    # ##########  WARNINGS  ##########
    hooks                = _StyleHooks()
    warnings.showwarning = hooks._showwarning


    # ##########  ERRORS  ##########
    shell = None
    if "IPython" in sys.modules:  # IPython is never imported here
        try:
            from IPython import get_ipython
            shell = get_ipython()  # None outside an IPython session
        except Exception:  # Broken or partial IPython installation
            shell = None


    # ##### OPTION 1: PYTHON SESSION OR SCRIPT #####
    if shell is None:
        sys.excepthook = hooks._excepthook


    # ##### OPTION 2: IPYTHON WITH ANOTHER CUSTOM HANDLER #####
    elif shell.custom_exceptions:
        warnings.warn(
                      "IPython already has a custom exception handler; it is kept, and the errors of PANORAMA are shown without colors.",
                      _PanoramaUserWarning,
                      stacklevel=3  # Points to the 'import panorama' line
                     )


    # ##### OPTION 3: IPYTHON / JUPYTER #####
    else:
        shell.set_custom_exc((Exception,), hooks._ipython_handler)
