from __future__ import annotations

# Standard library imports
import io
import sys
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence, Tuple

# Third-party imports
from rich.cells import cell_len
from rich.console import Console
from rich.table import Table
from rich.text import Text

# First-party imports
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.core.terminal.output.theme.enums import LineKind, ThemeRole
from hscaffold.core.terminal.output.theme.theme import Theme


class TerminalConsole:
    """The one writer of the kit: every command prints through it, rich or plain, wrapped and encoding-safe.

    Attributes:
        RULE_MAX (int): The longest rule drawn under a header, in columns.
        TABLE_WIDTH_COLS_MIN (int): The width from which a two-column table is drawn as a rich table.
        INPUT_MARKER (str): The text written after a question, with no line break.
        RICH_RULE (str): The character of a rich rule.
        PLAIN_RULE (str): The character of a plain rule.
        VARIATION_SELECTOR (str): The character U+FE0F, which asks for the emoji form of the character before it.
        GLUE (str): A private-use character that stands for a space inside a kept text while the line is split.
        probe (ModeProbe): Tells the mode, the width, the encoding and the streams.
        theme (Theme): The icons, words, markers and colours.
        logger (Logger): Logger of the console.

    Notes:
        - An icon and a wide letter count as two columns when a text is wrapped.
    """

    RULE_MAX: ClassVar[int] = 80
    TABLE_WIDTH_COLS_MIN: ClassVar[int] = 80
    INPUT_MARKER: ClassVar[str] = "> "
    RICH_RULE: ClassVar[str] = "─"
    PLAIN_RULE: ClassVar[str] = "-"
    VARIATION_SELECTOR: ClassVar[str] = "\ufe0f"
    GLUE: ClassVar[str] = "\ue000"

    def __init__(
        self,
        probe: Optional[ModeProbe] = None,
        theme: Optional[Theme] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the console.

        Args:
            probe (Optional[ModeProbe]): The mode probe, a default one when ``None``.
            theme (Optional[Theme]): The theme, a default one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.probe = probe if probe else ModeProbe()
        self.theme = theme if theme else Theme()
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

    def _wrap_line(self, line: str, width_cols: int, indent: int, keep: Optional[str] = None) -> List[str]:
        """Wrap one source line greedily on spaces.

        Args:
            line (str): The source line, without a line break.
            width_cols (int): The width in columns.
            indent (int): The number of spaces that start the second and later lines.
            keep (Optional[str]): A text that is never broken, such as an icon and its word, ``None`` for none.

        Returns:
            List[str]: The wrapped lines, never empty.
        """
        if keep and " " in keep:
            line = line.replace(keep, keep.replace(" ", self.GLUE))
        words = line.split()
        if not words:
            self.logger.debug("Kept an empty source line.")
            return [""]
        lines: List[str] = []
        current = words[0]
        for word in words[1:]:
            if self.cell_width(current) + 1 + self.cell_width(word) <= width_cols:
                current = f"{current} {word}"
            else:
                lines.append(current)
                current = " " * indent + word
        lines.append(current)
        self.logger.debug("Wrapped one source line into %d lines.", len(lines))
        return [text.replace(self.GLUE, " ") for text in lines]

    ############################
    # Publicly Exposed Methods #
    ############################

    def cell_width(self, text: str) -> int:
        """Count the columns a text takes.

        Args:
            text (str): The text, with no ANSI escape sequence.

        Returns:
            int: The number of columns.

        Notes:
            - U+FE0F counts 0 and makes the character before it count 2.
        """
        total = 0
        previous = 0
        for character in text:
            if character == self.VARIATION_SELECTOR:
                total += 2 - previous if previous < 2 else 0
                previous = 2
                continue
            previous = cell_len(character)
            total += previous
        self.logger.debug("Counted %d columns for %d characters.", total, len(text))
        return total

    def wrap(self, text: str, width_cols: Optional[int], indent: int = 0, keep: Optional[str] = None) -> List[str]:
        """Wrap a text to a width without cutting a word.

        Args:
            text (str): The text, whose source lines are split on a line break.
            width_cols (Optional[int]): The width in columns, ``None`` for no wrapping.
            indent (int): The number of spaces that start the second and later lines of a source line.
            keep (Optional[str]): A text never broken at its spaces, such as a badge, ``None`` for none.

        Returns:
            List[str]: The lines, never empty.

        Notes:
            - A word wider than the room left goes whole on a line of its own.
            - A kept text moves whole to the next line when it does not fit.
        """
        source = text.split("\n")
        if width_cols is None:
            self.logger.debug("Kept %d source lines unwrapped.", len(source))
            return source
        lines: List[str] = []
        for line in source:
            lines.extend(self._wrap_line(line, width_cols, indent, keep))
        self.logger.debug("Wrapped %d source lines into %d lines.", len(source), len(lines))
        return lines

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
            theme=self.theme.rich_theme(),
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
        text = f"{command}: {title}" if plain else f"{self.theme.command_icon(command)} {command}: {title}"
        lines = self.wrap(text, self.probe.width())
        self.logger.debug("Printed the header of %s.", command)
        self._print_lines([*self._styled(lines, ThemeRole.ACCENT), self._rule()])

    def line(self, kind: LineKind, text: str) -> None:
        """Print one line of a kind, behind its badge.

        Args:
            kind (LineKind): The kind of line.
            text (str): The text.
        """
        plain = self.probe.is_plain()
        badge = self.theme.badge(kind, plain)
        indent = self.cell_width(badge) + 1
        lines = self.wrap(f"{badge} {text}", self.probe.width(), indent)
        texts = self._styled(lines, None)
        self.logger.debug("Printed a %s line.", kind.value)
        if not plain:
            texts[0].stylize(self.theme.role(kind).value, 0, len(badge))
        self._print_lines(texts)

    def text(self, text: str, role: Optional[ThemeRole] = None) -> None:
        """Print a text wrapped to the width.

        Args:
            text (str): The text.
            role (Optional[ThemeRole]): The role that styles it in rich mode.
        """
        self._print_lines(self._styled(self.wrap(text, self.probe.width()), role))

    def table(self, rows: Sequence[Tuple[str, str]], headers: Tuple[str, str]) -> None:
        """Print two columns, as a rich table when the terminal is wide enough, else as lines.

        Args:
            rows (Sequence[Tuple[str, str]]): The name and value of each row.
            headers (Tuple[str, str]): The two column headers.
        """
        width = self.probe.width()
        if not self.probe.is_plain() and width is not None and width >= self.TABLE_WIDTH_COLS_MIN:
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
            lines.extend(self.wrap(f"{name}: {value}", width, 2))
        self._print_lines(self._styled(lines, None))

    def read(self, question: str) -> Optional[str]:
        """Ask a question and read one line of answer.

        Args:
            question (str): The question.

        Returns:
            Optional[str]: The answer stripped of surrounding whitespace, ``None`` at the end of input.
        """
        self._print_lines(self._styled(self.wrap(question, self.probe.width()), ThemeRole.ACCENT))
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
