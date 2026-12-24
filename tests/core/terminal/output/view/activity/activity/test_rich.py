from __future__ import annotations

import io

import pytest
from rich.text import Text

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.core.terminal.output.theme.enums import ThemeRole
from tests.core.terminal.output.view.activity.activity.helpers import (
    HEADER,
    RICH_BODY,
    lines_of,
    terminal_output,
    the_full_screen,
)


class TestRichActivity:
    def _styled_start(self, monkeypatch: pytest.MonkeyPatch, icon: str, role: ThemeRole) -> str:
        out = io.StringIO()
        monkeypatch.setattr(out, "isatty", lambda: True)
        environment = {"TERM": "xterm-256color", "COLUMNS": "100"}
        probe = ModeProbe(environment=environment, stdout=out, stdin=out)
        TerminalConsole(probe=probe).renderer().print(Text(icon, style=role.value))
        start = out.getvalue().split(icon)[0]
        assert start.startswith("\x1b[")
        return f"{start}{icon}"

    def test_the_header_starts_with_the_team_icon_and_is_ruled(self, monkeypatch: pytest.MonkeyPatch) -> None:
        lines = lines_of(terminal_output(monkeypatch, the_full_screen(), 100))
        assert lines[0] == f"👥 {HEADER}"
        assert set(lines[1]) == {"-"}

    def test_every_other_line_is_the_plain_one_with_icons(self, monkeypatch: pytest.MonkeyPatch) -> None:
        lines = lines_of(terminal_output(monkeypatch, the_full_screen(), 100))
        assert lines[2:] == RICH_BODY

    @pytest.mark.parametrize(
        ("icon", "word", "count"),
        [
            ("🔄", "Running", 2),
            ("👀", "In review", 1),
            ("⚠️", "Idle claim", 1),
            ("⏳", "Waiting for an approval", 1),
        ],
    )
    def test_each_icon_is_printed_beside_its_word(
        self, monkeypatch: pytest.MonkeyPatch, icon: str, word: str, count: int
    ) -> None:
        lines = lines_of(terminal_output(monkeypatch, the_full_screen(), 100))
        found = [line for line in lines if icon in line]
        assert len(found) == count
        assert all(line.lstrip().startswith(f"{icon} {word}") for line in found)

    @pytest.mark.parametrize(
        ("icon", "role"),
        [("🔄", ThemeRole.RUNNING), ("👀", ThemeRole.WARNING), ("⚠️", ThemeRole.WARNING)],
    )
    def test_each_state_is_coloured_with_its_role(
        self, monkeypatch: pytest.MonkeyPatch, icon: str, role: ThemeRole
    ) -> None:
        expected = self._styled_start(monkeypatch, icon, role)
        assert expected in terminal_output(monkeypatch, the_full_screen(), 100)
