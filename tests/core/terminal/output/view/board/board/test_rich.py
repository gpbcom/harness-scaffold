from __future__ import annotations

from typing import List

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from tests.core.terminal.output.view.board.board.helpers import (
    PLAIN_FULL,
    RICH_FULL,
    lines_of,
    terminal_output,
    text_of,
    the_full_screen,
)


class TestRichBoard:
    def test_the_full_screen_prints_the_rich_snapshot(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        assert lines_of(terminal_output(monkeypatch, the_full_screen(), 100)) == RICH_FULL

    def test_the_rich_screen_is_coloured(self, monkeypatch: pytest.MonkeyPatch) -> None:
        assert "\x1b[" in terminal_output(monkeypatch, the_full_screen(), 100)

    @pytest.mark.parametrize(
        ("icon", "name", "counts"),
        [
            ("🏁", "Done", [2, 2]),
            ("🔄", "Running", [1, 1]),
            ("👀", "In review", [1]),
            ("📋", "Planned", [1]),
            ("🟢", "Ready", [2]),
            ("📥", "Backlog", [1]),
        ],
    )
    def test_each_column_icon_goes_with_its_name_and_count(
        self, monkeypatch: pytest.MonkeyPatch, icon: str, name: str, counts: List[int]
    ) -> None:
        lines = lines_of(terminal_output(monkeypatch, the_full_screen(), 100))
        found = [line for line in lines if icon in line]
        assert len(found) == len(counts)
        for line, count in zip(found, counts, strict=True):
            assert line.startswith(f"  {icon} {name} ({count})")

    def test_no_color_prints_the_plain_screen(self, monkeypatch: pytest.MonkeyPatch) -> None:
        written = terminal_output(monkeypatch, the_full_screen(), 100, {"NO_COLOR": "1"})
        assert written == text_of(PLAIN_FULL)

    def test_no_line_is_wider_than_100_columns(self, monkeypatch: pytest.MonkeyPatch) -> None:
        lines = lines_of(terminal_output(monkeypatch, the_full_screen(), 100))
        assert lines
        assert max(TerminalConsole().cell_width(line) for line in lines) <= 100
