from __future__ import annotations

# Standard library imports
import codecs
import ctypes
import importlib
import io
import os
import sys
from logging import Logger, getLogger
from typing import ClassVar, Literal, Mapping, Optional, TextIO


class ModeProbe:
    """Tell whether to draw rich or plain output, whether anyone can answer a prompt, and the terminal width.

    Attributes:
        NO_COLOR_VARIABLE (str): Environment variable that turns colour off when non-empty.
        TERM_VARIABLE (str): Environment variable naming the terminal type.
        DUMB_TERM (str): Terminal type that cannot draw rich output.
        CI_VARIABLE (str): Environment variable set by continuous integration.
        COLUMNS_VARIABLE (str): Environment variable that forces the width.
        WIDTH_COLS_MIN (int): Width below which no wrapping is added.
        RICH_MARKUP (str): Markup mode of a help drawn by Rich.
        WINDOWS_NAME (str): The value of ``os.name`` on Windows.
        WINDOWS_MODULE (str): The module that gives the system handle of a descriptor on Windows.
        WINDOWS_LIBRARIES (str): The attribute of ``ctypes`` that loads the libraries of Windows.
        environment (Mapping[str, str]): The environment read.
        stdout (Optional[TextIO]): The given out stream.
        stdin (Optional[TextIO]): The given in stream.
        plain (bool): Whether plain output was asked for.
        non_interactive (bool): Whether non-interactive mode was asked for.
        logger (Logger): Logger of the probe.
    """

    NO_COLOR_VARIABLE: ClassVar[str] = "NO_COLOR"
    TERM_VARIABLE: ClassVar[str] = "TERM"
    DUMB_TERM: ClassVar[str] = "dumb"
    CI_VARIABLE: ClassVar[str] = "CI"
    COLUMNS_VARIABLE: ClassVar[str] = "COLUMNS"
    WIDTH_COLS_MIN: ClassVar[int] = 40
    RICH_MARKUP: ClassVar[Literal["rich"]] = "rich"
    WINDOWS_NAME: ClassVar[str] = "nt"
    WINDOWS_MODULE: ClassVar[str] = "msvcrt"
    WINDOWS_LIBRARIES: ClassVar[str] = "windll"

    def __init__(
        self,
        environment: Optional[Mapping[str, str]] = None,
        stdout: Optional[TextIO] = None,
        stdin: Optional[TextIO] = None,
        plain: bool = False,
        non_interactive: bool = False,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the probe.

        Args:
            environment (Optional[Mapping[str, str]]): The environment, ``os.environ`` when ``None``.
            stdout (Optional[TextIO]): The out stream, ``sys.stdout`` read at each call when ``None``.
            stdin (Optional[TextIO]): The in stream, ``sys.stdin`` read at each call when ``None``.
            plain (bool): Force plain output.
            non_interactive (bool): Force non-interactive mode.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.environment: Mapping[str, str] = os.environ if environment is None else environment
        self.stdout = stdout
        self.stdin = stdin
        self.plain = plain
        self.non_interactive = non_interactive
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _is_tty(self, stream: TextIO) -> bool:
        """Tell whether a stream is a terminal.

        Args:
            stream (TextIO): The stream to test.

        Returns:
            bool: ``False`` when the stream is not a TTY or is closed.
        """
        try:
            result = bool(stream.isatty())
        except ValueError:
            self.logger.debug("A stream is closed, so it is no terminal.")
            return False
        if result and os.name == type(self).WINDOWS_NAME:
            return self._is_console(stream)
        return result

    def _is_console(self, stream: TextIO) -> bool:
        """Tell whether a Windows stream that says it is a TTY is a console.

        Args:
            stream (TextIO): The stream to test.

        Returns:
            bool: ``False`` when the stream is a character device that is no console, such as ``NUL``.

        Notes:
            - **On Windows, ``isatty()`` is true for every character device**, ``NUL`` included, so a process whose
              input is ``NUL`` would be asked questions no one can answer. A console is the device whose mode
              ``GetConsoleMode`` can read.
            - A stream with no descriptor, a stand-in of the tests, keeps the answer of its ``isatty()``.
        """
        try:
            handle = importlib.import_module(type(self).WINDOWS_MODULE).get_osfhandle(stream.fileno())
        except (OSError, ValueError, io.UnsupportedOperation):
            self.logger.debug("A stream has no system handle, so its own answer is kept.")
            return True
        console_mode = ctypes.c_ulong()
        is_console = bool(
            getattr(ctypes, type(self).WINDOWS_LIBRARIES).kernel32.GetConsoleMode(
                ctypes.c_void_p(handle), ctypes.byref(console_mode)
            )
        )
        self.logger.debug("A Windows character device is %s console.", "a" if is_console else "no")
        return is_console

    ############################
    # Publicly Exposed Methods #
    ############################

    def out_stream(self) -> TextIO:
        """Return the out stream.

        Returns:
            TextIO: The given stdout, else ``sys.stdout`` now.
        """
        return self.stdout if self.stdout is not None else sys.stdout

    def in_stream(self) -> TextIO:
        """Return the in stream.

        Returns:
            TextIO: The given stdin, else ``sys.stdin`` now.
        """
        return self.stdin if self.stdin is not None else sys.stdin

    def encoding(self) -> str:
        """Return the normalised encoding of the out stream.

        Returns:
            str: The codec name, ``utf-8`` when the stream has none or the name is unknown.
        """
        name = getattr(self.out_stream(), "encoding", None)
        if not name:
            self.logger.debug("The out stream has no encoding, so utf-8 is assumed.")
            return "utf-8"
        try:
            return codecs.lookup(name).name
        except LookupError:
            self.logger.debug("The encoding of the out stream is unknown, so utf-8 is assumed.")
            return "utf-8"

    def is_interactive(self) -> bool:
        """Tell whether anyone can answer a prompt.

        Returns:
            bool: ``False`` when non-interactive mode, ``CI`` or a non-terminal input applies.
        """
        if self.non_interactive:
            self.logger.debug("Not interactive: non-interactive mode was asked for.")
            return False
        if self.environment.get(self.CI_VARIABLE):
            self.logger.debug("Not interactive: %s is set.", self.CI_VARIABLE)
            return False
        stdin = self.in_stream()
        if getattr(stdin, "closed", False):
            self.logger.debug("Not interactive: the input is closed.")
            return False
        if not self._is_tty(stdin):
            self.logger.debug("Not interactive: the input is not a terminal.")
            return False
        return True

    def is_plain(self) -> bool:
        """Tell whether the output must be plain.

        Returns:
            bool: ``True`` when any trigger of plain output applies.
        """
        if self.plain:
            self.logger.debug("Plain output: it was asked for.")
            return True
        if not self.is_interactive():
            self.logger.debug("Plain output: nobody can answer a prompt.")
            return True
        if not self._is_tty(self.out_stream()):
            self.logger.debug("Plain output: the output is not a terminal.")
            return True
        if self.environment.get(self.NO_COLOR_VARIABLE):
            self.logger.debug("Plain output: %s is set.", self.NO_COLOR_VARIABLE)
            return True
        if self.environment.get(self.TERM_VARIABLE, "").strip().lower() == self.DUMB_TERM:
            self.logger.debug("Plain output: %s is dumb.", self.TERM_VARIABLE)
            return True
        if self.encoding() != "utf-8":
            self.logger.debug("Plain output: the encoding is not utf-8.")
            return True
        return False

    def width(self) -> Optional[int]:
        """Return the current width of the terminal, never cached.

        Returns:
            Optional[int]: The width, ``None`` when unknown or below ``WIDTH_COLS_MIN``.
        """
        stream = self.out_stream()
        if not self._is_tty(stream):
            return None
        columns: Optional[int] = None
        text = self.environment.get(self.COLUMNS_VARIABLE, "").strip()
        if text.isdecimal() and int(text) > 0:
            columns = int(text)
        else:
            try:
                columns = os.get_terminal_size(stream.fileno()).columns
            except (OSError, ValueError, io.UnsupportedOperation):
                self.logger.debug("The width of the terminal is unknown.")
                return None
        if columns < self.WIDTH_COLS_MIN:
            self.logger.debug("The width is below %d, so it is treated as unknown.", self.WIDTH_COLS_MIN)
            return None
        return columns

    def help_markup(self) -> Optional[Literal["rich"]]:
        """Choose the markup mode of the command help and the usage errors.

        Returns:
            Optional[Literal["rich"]]: ``None`` in plain mode, for plain text, and ``"rich"`` otherwise.

        Notes:
            - **Typer forces Rich's terminal styles when ``GITHUB_ACTIONS`` is set, even piped or with
              ``NO_COLOR``,** and only a markup mode of ``None`` turns them off (REQ-T09-03).
        """
        plain = self.is_plain()
        self.logger.debug("Help markup: %s.", "plain" if plain else self.RICH_MARKUP)
        return None if plain else self.RICH_MARKUP
