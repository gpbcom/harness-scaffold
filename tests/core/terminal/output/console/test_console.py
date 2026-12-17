from __future__ import annotations

import io
import re
from typing import Callable, ClassVar, List, Pattern, Tuple

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.console.line.line import LineWrapper
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.output.theme.theme import Theme


class TestConsole:
    ANSI: ClassVar[Pattern[str]] = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
    LONG_TEXT: ClassVar[str] = (
        "alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu xi omicron pi rho sigma tau"
    )
    ROWS: ClassVar[List[Tuple[str, str]]] = [
        ("name", "hscaffold"),
        ("version", "1.2.3"),
        ("description", "a long value " + LONG_TEXT),
    ]

    def _out(self, console: TerminalConsole) -> str:
        stream = console.probe.out_stream()
        assert isinstance(stream, io.StringIO)
        return stream.getvalue()

    def _write_everything(self, console: TerminalConsole) -> None:
        console.header("init", "Create a project")
        console.line(LineKind.DONE, self.LONG_TEXT)
        console.line(LineKind.NEXT_STEP, self.LONG_TEXT)
        console.text(self.LONG_TEXT)
        console.table(self.ROWS, ("Key", "Value"))

    def _bytes_console(self, encoding: str) -> Tuple[TerminalConsole, io.BytesIO]:
        buffer = io.BytesIO()
        stdout = io.TextIOWrapper(buffer, encoding=encoding, newline="\n")
        probe = ModeProbe(environment={"TERM": "xterm-256color"}, stdout=stdout, stdin=io.StringIO())
        return TerminalConsole(probe=probe), buffer

    def test_a_rich_done_line_holds_its_icon_word_and_a_colour_code(
        self, rich_console: Callable[[int], TerminalConsole]
    ) -> None:
        console = rich_console(120)
        console.line(LineKind.DONE, "finished")
        out = self._out(console)
        assert "✅ done" in out
        assert "\x1b[" in out

    @pytest.mark.parametrize("kind", list(LineKind))
    def test_every_rich_line_kind_holds_its_word_right_after_its_icon(
        self, rich_console: Callable[[int], TerminalConsole], kind: LineKind
    ) -> None:
        console = rich_console(120)
        console.line(kind, "text")
        theme = Theme()
        assert self.ANSI.sub("", self._out(console)).startswith(f"{theme.icon(kind)} {theme.word(kind)}")

    @pytest.mark.parametrize("make", ["piped_console", "no_color_console"])
    def test_plain_output_has_a_marker_no_escape_no_return_and_only_ascii(
        self, request: pytest.FixtureRequest, make: str
    ) -> None:
        console = request.getfixturevalue(make)(120)
        console.line(LineKind.DONE, "done")
        out = self._out(console)
        assert "[ok] done" in out
        assert "\x1b" not in out
        assert "\r" not in out
        assert out.isascii()

    def test_no_color_keeps_the_lines_of_piped_plain_output(
        self,
        no_color_console: Callable[[int], TerminalConsole],
        piped_console: Callable[[int], TerminalConsole],
    ) -> None:
        colourless, piped = no_color_console(60), piped_console(60)
        self._write_everything(colourless)
        self._write_everything(piped)
        assert self._out(colourless) == self._out(piped)

    def test_a_rich_header_starts_with_its_icon_and_a_rule_of_box_characters(
        self, rich_console: Callable[[int], TerminalConsole]
    ) -> None:
        console = rich_console(120)
        console.header("init", "Create a project")
        lines = self.ANSI.sub("", self._out(console)).splitlines()
        assert lines[0].startswith("🧰 init: ")
        assert lines[-1] == "─" * 80

    def test_a_plain_header_starts_with_its_command_and_a_rule_of_hyphens(
        self, piped_console: Callable[[int], TerminalConsole]
    ) -> None:
        console = piped_console(120)
        console.header("init", "Create a project")
        lines = self._out(console).splitlines()
        assert lines[0].startswith("init: ")
        assert lines[-1] == "-" * 80

    @pytest.mark.parametrize(("width", "length"), [(120, 80), (80, 80), (40, 40)])
    def test_the_rule_is_the_width_up_to_eighty(
        self, piped_console: Callable[[int], TerminalConsole], width: int, length: int
    ) -> None:
        console = piped_console(width)
        console.header("init", "Create a project")
        assert self._out(console).splitlines()[-1] == "-" * length

    @pytest.mark.parametrize("make", ["rich_console", "piped_console"])
    def test_at_forty_columns_no_line_is_wider_and_no_word_is_cut(
        self, request: pytest.FixtureRequest, make: str
    ) -> None:
        console = request.getfixturevalue(make)(40)
        self._write_everything(console)
        lines: List[str] = self.ANSI.sub("", self._out(console)).splitlines()
        wrapper = LineWrapper()
        assert all(wrapper.cell_width(line) <= 40 for line in lines)
        words = set(" ".join(lines).split())
        assert set(self.LONG_TEXT.split()) <= words

    def test_a_table_at_120_columns_in_rich_mode_is_a_table(
        self, rich_console: Callable[[int], TerminalConsole]
    ) -> None:
        console = rich_console(120)
        console.table(self.ROWS, ("Key", "Value"))
        out = self.ANSI.sub("", self._out(console))
        assert "name: hscaffold" not in out
        assert "Key" in out
        assert "Value" in out
        assert "hscaffold" in out

    @pytest.mark.parametrize("width", [79, 40])
    def test_a_narrow_rich_table_is_one_name_value_line_per_row(
        self, rich_console: Callable[[int], TerminalConsole], width: int
    ) -> None:
        console = rich_console(width)
        console.table(self.ROWS, ("Key", "Value"))
        out = self.ANSI.sub("", self._out(console))
        assert "name: hscaffold" in out
        assert "version: 1.2.3" in out
        assert "description: " in out

    def test_a_plain_table_is_one_name_value_line_per_row(
        self, piped_console: Callable[[int], TerminalConsole]
    ) -> None:
        console = piped_console(120)
        console.table(self.ROWS, ("Key", "Value"))
        lines = self._out(console).splitlines()
        assert lines[0] == "name: hscaffold"
        assert lines[1] == "version: 1.2.3"
        assert lines[2].startswith("description: ")

    def test_an_ascii_stream_gets_a_question_mark_for_a_character_it_cannot_hold(self) -> None:
        console, buffer = self._bytes_console("ascii")
        console.write("C:\\Users\\Zoë\\projet")
        assert buffer.getvalue() == b"C:\\Users\\Zo?\\projet\n"

    def test_a_cp1252_stream_keeps_an_accent_and_replaces_an_emoji(self) -> None:
        console, buffer = self._bytes_console("cp1252")
        console.write("Zoë ✅")
        written = buffer.getvalue().decode("cp1252")
        assert written.startswith("Zoë")
        assert "✅" not in written
        assert written.endswith("\n")

    def test_read_returns_the_stripped_line_and_echoes_it_on_a_stream_without_a_descriptor(self) -> None:
        stdin = io.StringIO("  blue  \n")
        stdout = io.StringIO()
        console = TerminalConsole(probe=ModeProbe(environment={"COLUMNS": "80"}, stdout=stdout, stdin=stdin))
        assert console.read("Colour?") == "blue"
        assert stdout.getvalue().startswith("Colour?")
        assert stdout.getvalue().endswith("> blue\n")

    def test_read_writes_the_question_then_the_marker(self) -> None:
        stdout = io.StringIO()
        console = TerminalConsole(
            probe=ModeProbe(environment={"COLUMNS": "80"}, stdout=stdout, stdin=io.StringIO("yes\n"))
        )
        console.read("Continue?")
        assert stdout.getvalue().startswith("Continue?")
        assert "> " in stdout.getvalue()
        assert stdout.getvalue().index("Continue?") < stdout.getvalue().index("> ")

    def test_read_returns_none_at_the_end_of_input(self, piped_console: Callable[[int], TerminalConsole]) -> None:
        assert piped_console(80).read("Continue?") is None

    def test_a_path_with_spaces_and_backslashes_is_printed_as_given(
        self, piped_console: Callable[[int], TerminalConsole]
    ) -> None:
        console = piped_console(120)
        path = "C:\\Users\\Jane Doe\\my project"
        console.text(path)
        assert path in self._out(console)
