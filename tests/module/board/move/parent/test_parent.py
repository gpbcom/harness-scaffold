from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.cache.cache import BoardCache
from hscaffold.model.module.board.cache.pending.pending import PendingMove
from hscaffold.module.board.board.file.file import BoardFile
from hscaffold.module.board.move.parent.parent import ParentMove
from tests.module.board.move.stand_in_tool import StandInTool


class TestParentMove:
    def test_the_epic_moves_to_running_when_its_first_ticket_is_planned(
        self, root: Path, tool: StandInTool, console: TerminalConsole
    ) -> None:
        register = BoardFile(root).read()
        cache = BoardCache().moved("T1.01", TicketState.PLANNED)

        record = register.find("T1.01")
        assert record is not None
        result = asyncio.run(ParentMove(tool, console).follow(cache, register, record))

        assert "move #2 running" in tool.calls
        assert result.state_of("E1.1") == TicketState.RUNNING

    @pytest.mark.parametrize(
        ("first", "second"),
        [
            (TicketState.BACKLOG, TicketState.BACKLOG),
            (TicketState.BACKLOG, TicketState.READY),
            (TicketState.READY, TicketState.BACKLOG),
            (TicketState.READY, TicketState.READY),
        ],
    )
    def test_an_epic_whose_tickets_are_in_backlog_or_ready_is_never_moved_to_running(
        self,
        root: Path,
        tool: StandInTool,
        console: TerminalConsole,
        first: TicketState,
        second: TicketState,
    ) -> None:
        register = BoardFile(root).read()
        cache = BoardCache().moved("T1.01", first).moved("T1.02", second)

        record = register.find("T1.01")
        assert record is not None
        result = asyncio.run(ParentMove(tool, console).follow(cache, register, record))

        assert "move #2 running" not in tool.calls
        assert result.state_of("E1.1") != TicketState.RUNNING

    def test_the_epic_then_the_phase_move_to_done_when_the_last_ticket_is_done(
        self, root: Path, tool: StandInTool, console: TerminalConsole
    ) -> None:
        register = BoardFile(root).read()
        cache = (
            BoardCache()
            .moved("E1.2", TicketState.DONE)
            .moved("T1.03", TicketState.DONE)
            .moved("T1.01", TicketState.DONE)
            .moved("T1.02", TicketState.DONE)
        )

        record = register.find("T1.02")
        assert record is not None
        result = asyncio.run(ParentMove(tool, console).follow(cache, register, record))

        assert tool.calls == ["move #2 done", "move #1 done"]
        assert result.state_of("E1.1") == TicketState.DONE
        assert result.state_of("P1") == TicketState.DONE

    def test_a_parent_move_that_fails_is_queued_and_printed_once(
        self, root: Path, tool: StandInTool, console: TerminalConsole, capsys: pytest.CaptureFixture[str]
    ) -> None:
        register = BoardFile(root).read()
        cache = BoardCache().moved("T1.01", TicketState.PLANNED).moved("P1", TicketState.RUNNING)
        tool.unreachable = True

        record = register.find("T1.01")
        assert record is not None
        result = asyncio.run(ParentMove(tool, console).follow(cache, register, record))

        lines = capsys.readouterr().out.splitlines()
        assert result.pending == [PendingMove(roadmap_id="E1.1", state=TicketState.RUNNING)]
        assert len(lines) == 1
        assert "The move of E1.1 to running is pending" in lines[0]
        assert "The tool cannot be reached." in lines[0]
