from __future__ import annotations

import pytest

from hscaffold.model.module.board.activity.unknown.unknown import ActivityUnknownLine
from hscaffold.model.module.board.view.link.link import BoardLink
from tests.core.terminal.output.view.activity.activity.helpers import (
    NOTE,
    PLAIN_NARROW,
    a_screen,
    a_ticket,
    lines_of,
    one_ticket_screen,
    plain_output,
    terminal_output,
    text_of,
    the_full_screen,
)


class TestNarrowActivity:
    PLAIN = {"NO_COLOR": "1"}

    @pytest.mark.parametrize("width_cols", [40, 60, 79])
    def test_every_line_is_printed_with_the_cells_on_a_second_line(
        self, monkeypatch: pytest.MonkeyPatch, width_cols: int
    ) -> None:
        written = terminal_output(monkeypatch, the_full_screen(), width_cols, self.PLAIN)
        assert written == text_of(PLAIN_NARROW)

    def test_the_rich_cells_move_to_a_second_line(self, monkeypatch: pytest.MonkeyPatch) -> None:
        lines = lines_of(terminal_output(monkeypatch, the_full_screen(), 60))
        first = lines.index("  👀 In review T6.09 Claim a ticket  claimed 3 days")
        assert lines[first + 1] == "    PR #212  checks: passed"

    def test_an_unknown_line_moves_its_cells_above_its_note(self, monkeypatch: pytest.MonkeyPatch) -> None:
        ticket = a_ticket("T6.16", "Shared board", link=BoardLink(worktree="../w"))
        screen = a_screen(unknown=[ActivityUnknownLine(account="octo-cat", ticket=ticket)])
        lines = lines_of(terminal_output(monkeypatch, screen, 60, self.PLAIN))
        first = lines.index("unknown (octo-cat)  T6.16 Shared board  claimed 1 day")
        assert lines[first + 1 : first + 3] == ["    worktree ../w", NOTE]

    def test_a_ticket_with_no_cell_has_no_second_line(self, monkeypatch: pytest.MonkeyPatch) -> None:
        screen = one_ticket_screen(a_ticket("T6.01", "Board model"))
        lines = lines_of(terminal_output(monkeypatch, screen, 60, self.PLAIN))
        assert lines[-1] == "  running T6.01 Board model  claimed 1 day"

    @pytest.mark.parametrize(("width_cols", "moved"), [(79, True), (80, False)])
    def test_a_terminal_is_narrow_under_80_columns(
        self, monkeypatch: pytest.MonkeyPatch, width_cols: int, moved: bool
    ) -> None:
        screen = one_ticket_screen(a_ticket("T6.01", "Board model", link=BoardLink(worktree="../w")))
        lines = lines_of(terminal_output(monkeypatch, screen, width_cols, self.PLAIN))
        assert ("    worktree ../w" in lines) is moved
        assert ("  running T6.01 Board model  claimed 1 day  worktree ../w" in lines) is not moved

    def test_a_pipe_is_never_narrow(self) -> None:
        screen = one_ticket_screen(a_ticket("T6.01", "Board model", link=BoardLink(worktree="../w")))
        assert "  running T6.01 Board model  claimed 1 day  worktree ../w" in lines_of(plain_output(screen))
