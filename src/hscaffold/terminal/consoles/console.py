from __future__ import annotations

# Standard library imports
import io
import sys
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence, Tuple

# Third-party imports
from rich.console import Console
from rich.table import Table
from rich.text import Text

# First-party imports
from hscaffold.terminal.lines.line_wrapper import LineWrapper
from hscaffold.terminal.modes.mode_probe import ModeProbe
from hscaffold.terminal.themes.enums import LineKind, ThemeRole
from hscaffold.terminal.themes.theme_icons import ThemeIcons
from hscaffold.terminal.themes.theme_palette import ThemePalette


class TerminalConsole:
    """The one writer of the kit: every command prints through it, rich or plain, wrapped and encoding-safe.

    Attributes:
        RULE_MAX (int): The longest rule drawn under a header, in columns.
        TABLE_MIN_WIDTH (int): The width from which a two-column table is drawn as a rich table.
        INPUT_MARKER (str): The text written after a question, with no line break.
        RICH_RULE (str): The character of a rich rule.
        PLAIN_RULE (str): The character of a plain rule.
        probe (ModeProbe): Tells the mode, the width, the encoding and the streams.
        palette (ThemePalette): The colour theme.
        icons (ThemeIcons): The icons, words and markers.
        wrapper (LineWrapper): Wraps the lines to the width.
        logger (Logger): Logger of the console.
    """

    RULE_MAX: ClassVar[int] = 80
    TABLE_MIN_WIDTH: ClassVar[int] = 80
    INPUT_MARKER: ClassVar[str] = "> "
    RICH_RULE: ClassVar[str] = "─"
    PLAIN_RULE: ClassVar[str] = "-"

    def __init__(
        self,
        probe: Optional[ModeProbe] = None,
        palette: Optional[ThemePalette] = None,
        icons: Optional[ThemeIcons] = None,
        wrapper: Optional[LineWrapper] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the console.

        Args:
            probe (Optional[ModeProbe]): The mode probe, a default one when ``None``.
            palette (Optional[ThemePalette]): The palette, a default one when ``None``.
            icons (Optional[ThemeIcons]): The icon set, a default one when ``None``.
            wrapper (Optional[LineWrapper]): The line wrapper, a default one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.probe = probe if probe else ModeProbe()
        self.palette = palette if palette else ThemePalette()
        self.icons = icons if icons else ThemeIcons()
        self.wrapper = wrapper if wrapper else LineWrapper()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _emit(self, text: str, newline: bool) -> None:
        """Write a text to the out stream, replacing what its encoding cannot hold.

        Args:
            text (str): The text.
            newline (bool): Whether to end it with a line break.

        Notes:
            - In plain mode no ESC and no CR is written.
        """
        if self.probe.is_plain():
            text = text.replace("\x1b", "").replace("\r", "")
        encoding = self.probe.encoding()
        safe = text.encode(encoding, errors="replace").decode(encoding)
        if safe != text:
            self.logger.debug("Replaced characters the %s encoding cannot hold.", encoding)
        stream = self.probe.out_stream()
        stream.write(safe + ("\n" if newline else ""))
        stream.flush()

    def _print_lines(self, lines: List[Text]) -> None:
        """Print styled lines, through rich or through plain writes.

        Args:
            lines (List[Text]): The wrapped lines.
        """
        if self.probe.is_plain():
            self.logger.debug("Printed %d lines in plain mode.", len(lines))
            for line in lines:
                self._emit(line.plain, True)
            return
        self.logger.debug("Printed %d lines in rich mode.", len(lines))
        console = self.renderer()
        for line in lines:
            console.print(line, soft_wrap=True)

    def _styled(self, lines: List[str], role: Optional[ThemeRole]) -> List[Text]:
        """Turn lines into rich texts of one role.

        Args:
            lines (List[str]): The lines.
            role (Optional[ThemeRole]): The role, ``None`` for no style.

        Returns:
            List[Text]: The texts, unstyled in plain mode.
        """
        style = role.value if role is not None and not self.probe.is_plain() else ""
        self.logger.debug("Styled %d lines with %r.", len(lines), style)
        return [Text(line, style=style) for line in lines]

    def _rule(self) -> Text:
        """Build the rule drawn under a header.

        Returns:
            Text: The rule, as wide as the terminal up to ``RULE_MAX``.
        """
        width = min(self.probe.width() or self.RULE_MAX, self.RULE_MAX)
        self.logger.debug("Built a rule of %d columns.", width)
        if self.probe.is_plain():
            return Text(self.PLAIN_RULE * width)
        return Text(self.RICH_RULE * width, style=ThemeRole.MUTED.value)

    ############################
    # Publicly Exposed Methods #
    ############################

    def renderer(self) -> Console:
        """Build a rich console on the out stream.

        Returns:
            Console: A new console, with the theme and the width of now.
        """
        plain = self.probe.is_plain()
        stream = self.probe.out_stream()
        width = self.probe.width() or self.RULE_MAX
        self.logger.debug("Built a %s renderer of %d columns.", "plain" if plain else "rich", width)
        return Console(
            file=stream,
            width=width,
            force_terminal=not plain,
            no_color=plain,
            color_system=None if plain else "standard",
            theme=self.palette.theme(),
            highlight=False,
            markup=False,
            emoji=False,
            soft_wrap=True,
            legacy_windows=None if stream is sys.__stdout__ else False,
        )

    def write(self, text: str) -> None:
        """Write a text and a line break to the out stream.

        Args:
            text (str): The text, whose unencodable characters become ``?``.
        """
        self._emit(text, True)

    def header(self, command: str, title: str) -> None:
        """Print the header of a command, then a rule.

        Args:
            command (str): The command name.
            title (str): The title of the command.
        """
        plain = self.probe.is_plain()
        text = f"{command}: {title}" if plain else f"{self.icons.command_icon(command)} {command}: {title}"
        lines = self.wrapper.wrap(text, self.probe.width())
        self.logger.debug("Printed the header of %s.", command)
        self._print_lines([*self._styled(lines, ThemeRole.ACCENT), self._rule()])

    def line(self, kind: LineKind, text: str) -> None:
        """Print one line of a kind, behind its badge.

        Args:
            kind (LineKind): The kind of line.
            text (str): The text.
        """
        plain = self.probe.is_plain()
        badge = self.icons.badge(kind, plain)
        indent = self.wrapper.cell_width(badge) + 1
        lines = self.wrapper.wrap(f"{badge} {text}", self.probe.width(), indent)
        texts = self._styled(lines, None)
        self.logger.debug("Printed a %s line.", kind.value)
        if not plain:
            texts[0].stylize(self.icons.role(kind).value, 0, len(badge))
        self._print_lines(texts)

    def text(self, text: str, role: Optional[ThemeRole] = None) -> None:
        """Print a text wrapped to the width.

        Args:
            text (str): The text.
            role (Optional[ThemeRole]): The role that styles it in rich mode.
        """
        self._print_lines(self._styled(self.wrapper.wrap(text, self.probe.width()), role))

    def table(self, rows: Sequence[Tuple[str, str]], headers: Tuple[str, str]) -> None:
        """Print two columns, as a rich table when the terminal is wide enough, else as lines.

        Args:
            rows (Sequence[Tuple[str, str]]): The name and value of each row.
            headers (Tuple[str, str]): The two column headers.
        """
        width = self.probe.width()
        if not self.probe.is_plain() and width is not None and width >= self.TABLE_MIN_WIDTH:
            self.logger.debug("Drew a table of %d rows.", len(rows))
            table = Table(highlight=False, header_style=ThemeRole.ACCENT.value, footer_style="none")
            table.add_column(headers[0])
            table.add_column(headers[1])
            for name, value in rows:
                table.add_row(Text(name), Text(value))
            self.renderer().print(table)
            return
        self.logger.debug("Drew %d rows as lines.", len(rows))
        lines: List[str] = []
        for name, value in rows:
            lines.extend(self.wrapper.wrap(f"{name}: {value}", width, 2))
        self._print_lines(self._styled(lines, None))

    def read(self, question: str) -> Optional[str]:
        """Ask a question and read one line of answer.

        Args:
            question (str): The question.

        Returns:
            Optional[str]: The answer stripped of surrounding whitespace, ``None`` at the end of input.
        """
        self._print_lines(self._styled(self.wrapper.wrap(question, self.probe.width()), ThemeRole.ACCENT))
        self._emit(self.INPUT_MARKER, False)
        stdin = self.probe.in_stream()
        answer = stdin.readline()
        if answer == "":
            self.logger.debug("Reached the end of input.")
            return None
        try:
            stdin.fileno()
        except (OSError, ValueError, io.UnsupportedOperation):
            self.logger.debug("The input has no descriptor, so the answer is echoed.")
            self._emit(answer.strip(), True)
        return answer.strip()
