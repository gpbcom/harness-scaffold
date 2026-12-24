from __future__ import annotations

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.view.screen.screen import BoardScreen
from tests.core.terminal.output.view.board.board.helpers import (
    a_phase,
    a_ticket,
    lines_of,
    plain_output,
    terminal_output,
    the_full_screen,
)


class TestNarrowBoard:
    LONG_TITLE = "Publish the release with automerge on every branch"
    PLAIN = {"NO_COLOR": "1"}

    def _one_ticket(self, title: str) -> BoardScreen:
        ticket = a_ticket("T6.04", title, TicketState.PLANNED, "ben")
        return BoardScreen(project="PROJECT", phases=[a_phase([ticket])])

    def test_the_details_move_to_a_second_line(self, monkeypatch: pytest.MonkeyPatch) -> None:
        lines = lines_of(terminal_output(monkeypatch, the_full_screen(), 60))
        first = lines.index("    T6.03 Board in the terminal")
        assert lines[first + 1] == "      ana, worktree ../p-tickets/T6.03"
        review = lines.index("    T5.11 Resume a stopped run")
        assert lines[review + 1] == "      ben, PR #212, checks: 1 failed"

    def test_the_plain_details_move_to_a_second_line(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        lines = lines_of(terminal_output(monkeypatch, the_full_screen(), 60, self.PLAIN))
        first = lines.index("    running T6.03 Board in the terminal")
        assert lines[first + 1] == "      ana, worktree ../p-tickets/T6.03"

    def test_a_ticket_without_details_has_no_second_line(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        lines = lines_of(terminal_output(monkeypatch, the_full_screen(), 60, self.PLAIN))
        first = lines.index("    ready T6.05 Branch verdicts")
        assert lines[first + 1] == "    ready T6.06 Release notes"

    def test_no_line_is_wider_than_the_terminal(self, monkeypatch: pytest.MonkeyPatch) -> None:
        console = TerminalConsole()
        lines = lines_of(terminal_output(monkeypatch, the_full_screen(), 60))
        assert lines
        assert max(console.cell_width(line) for line in lines) <= 60

    @pytest.mark.parametrize(("width_cols", "moved"), [(79, True), (80, False)])
    def test_a_terminal_is_narrow_under_80_columns(
        self, monkeypatch: pytest.MonkeyPatch, width_cols: int, moved: bool
    ) -> None:
        screen = self._one_ticket("Publish with automerge")
        lines = lines_of(terminal_output(monkeypatch, screen, width_cols))
        assert ("      ben" in lines) is moved
        assert ("    T6.04 Publish with automerge, ben" in lines) is not moved

    def test_a_long_title_is_cut_with_an_ellipsis(self, monkeypatch: pytest.MonkeyPatch) -> None:
        lines = lines_of(terminal_output(monkeypatch, self._one_ticket(self.LONG_TITLE), 60))
        assert "    T6.04 Publish the release wit…" in lines

    def test_a_long_plain_title_is_cut_with_three_dots(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        written = terminal_output(monkeypatch, self._one_ticket(self.LONG_TITLE), 60, self.PLAIN)
        assert "    planned T6.04 Publish the release w..." in lines_of(written)
        assert written.isascii()

    def test_a_title_of_24_columns_is_kept_whole(self, monkeypatch: pytest.MonkeyPatch) -> None:
        title = "a" * 24
        lines = lines_of(terminal_output(monkeypatch, self._one_ticket(title), 60))
        assert f"    T6.04 {title}" in lines

    def test_a_wide_title_is_cut_by_columns_and_not_by_characters(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        lines = lines_of(terminal_output(monkeypatch, self._one_ticket("漢" * 13), 60))
        assert "    T6.04 " + "漢" * 11 + "…" in lines

    def test_a_pipe_is_never_narrow(self) -> None:
        lines = lines_of(plain_output(self._one_ticket(self.LONG_TITLE)))
        assert f"    planned T6.04 {self.LONG_TITLE}, ben" in lines
