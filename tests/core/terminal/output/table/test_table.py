from __future__ import annotations

import io
import re
from pathlib import Path
from typing import Callable, List, Tuple

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.console.line.line import LineWrapper
from hscaffold.core.terminal.output.table.table import SummaryTable

ConsoleKit = Tuple[TerminalConsole, io.StringIO, io.StringIO]
MakeConsole = Callable[..., ConsoleKit]


class TestSummaryTable:
    ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
    KEYS = ["project.name", "git.host", "ai-tools"]
    VALUES = ["my-app", "github", "claude-code, gemini-cli"]
    GROUPS = ["Claude Code (project)", "Rules"]
    TITLE = "Ready to write"

    def _summary(
        self, make_console: MakeConsole, width: int, no_color: bool
    ) -> Tuple[SummaryTable, io.StringIO, io.StringIO]:
        console, out, keys = make_console(width=width, no_color=no_color)
        summary = SummaryTable(console, self.TITLE)
        for key, value in zip(self.KEYS, self.VALUES, strict=True):
            summary.answer(key, value)
        summary.file_group("Claude Code (project)", 38)
        summary.file_group("Rules", 1)
        return summary, out, keys

    def _shown(self, make_console: MakeConsole, width: int, no_color: bool = False) -> str:
        summary, out, _ = self._summary(make_console, width, no_color)
        summary.show()
        return self.ANSI.sub("", out.getvalue())

    @pytest.mark.parametrize("no_color", [False, True])
    def test_every_key_value_and_group_is_shown(self, make_console: MakeConsole, no_color: bool) -> None:
        text = self._shown(make_console, 120, no_color)
        for expected in self.KEYS + self.VALUES + self.GROUPS:
            assert expected in text

    @pytest.mark.parametrize("no_color", [False, True])
    def test_file_counts_are_singular_or_plural(self, make_console: MakeConsole, no_color: bool) -> None:
        text = self._shown(make_console, 120, no_color)
        assert "38 files" in text
        assert "1 file" in text
        assert "1 files" not in text

    @pytest.mark.parametrize("no_color", [False, True])
    def test_the_title_and_both_section_titles_are_shown(self, make_console: MakeConsole, no_color: bool) -> None:
        text = self._shown(make_console, 120, no_color)
        assert self.TITLE in text
        assert SummaryTable.ANSWERS_TITLE in text
        assert SummaryTable.FILES_TITLE in text

    def test_the_answers_keep_the_order_they_were_added_in(self, make_console: MakeConsole) -> None:
        text = self._shown(make_console, 120)
        positions = [text.index(key) for key in self.KEYS]
        assert positions == sorted(positions)

    def test_the_answers_are_a_table_in_rich_mode_at_120_columns(self, make_console: MakeConsole) -> None:
        text = self._shown(make_console, 120)
        for header in SummaryTable.KEY_HEADERS:
            assert header in text

    @pytest.mark.parametrize(
        ("width", "no_color"),
        [(79, False), (40, False), (120, True), (79, True), (40, True)],
    )
    def test_each_answer_is_a_key_value_line_when_narrow_or_plain(
        self, make_console: MakeConsole, width: int, no_color: bool
    ) -> None:
        text = self._shown(make_console, width, no_color)
        assert "project.name: my-app" in text
        assert "git.host: github" in text

    def test_no_line_is_wider_than_40_columns_and_no_word_is_cut(self, make_console: MakeConsole) -> None:
        text = self._shown(make_console, 40)
        wrapper = LineWrapper()
        for line in text.splitlines():
            assert wrapper.cell_width(line) <= 40
        source = " ".join(self.KEYS + self.VALUES + self.GROUPS).split()
        known = set(source) | set(f"{self.TITLE} Answers Files to write file files 1 38 Key Answer Group".split())
        words: List[str] = text.split()
        for word in words:
            stripped = word.strip(":,")
            assert stripped in {k.strip(":,") for k in known} or word in known, word

    @pytest.mark.parametrize("width", [120, 79, 40])
    def test_plain_output_holds_no_escape_character(self, make_console: MakeConsole, width: int) -> None:
        summary, out, _ = self._summary(make_console, width, True)
        summary.show()
        assert "\x1b" not in out.getvalue()

    def test_showing_reads_no_input_and_writes_no_file(self, make_console: MakeConsole, tmp_path: Path) -> None:
        summary, _, keys = self._summary(make_console, 120, False)
        summary.show()
        assert keys.tell() == 0
        assert list(tmp_path.iterdir()) == []
