from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.cache.pending.pending import PendingMove
from hscaffold.model.module.board.move.enums import BoardMoveOutcome
from hscaffold.module.board.move.cache.cache import BoardCacheFile
from hscaffold.module.board.move.move import BoardMove
from tests.module.board.move.stand_in_tool import StandInTool


class TestUnreachable:
    def test_an_unreachable_tool_leaves_the_move_pending_and_prints_one_line(
        self, root: Path, tool: StandInTool, console: TerminalConsole, capsys: pytest.CaptureFixture[str]
    ) -> None:
        tool.unreachable = True

        outcome = asyncio.run(BoardMove(root, console=console, adapter=tool).move("T1.01", TicketState.RUNNING))

        lines = capsys.readouterr().out.splitlines()
        assert outcome == BoardMoveOutcome.PENDING
        assert len(lines) == 1
        assert "The move of T1.01 to running is pending" in lines[0]
        assert BoardCacheFile(root).read().pending == [PendingMove(roadmap_id="T1.01", state=TicketState.RUNNING)]

    def test_the_next_move_with_the_tool_back_replays_the_pending_move_first(
        self, root: Path, tool: StandInTool, console: TerminalConsole
    ) -> None:
        move = BoardMove(root, console=console, adapter=tool)
        tool.unreachable = True
        asyncio.run(move.move("T1.01", TicketState.PLANNED))
        tool.unreachable = False

        outcome = asyncio.run(move.move("T1.02", TicketState.PLANNED))

        ticket_calls = [call for call in tool.calls if call.startswith(("move #4 ", "move #5 "))]
        assert outcome == BoardMoveOutcome.MOVED
        assert ticket_calls == ["move #4 planned", "move #5 planned"]
        assert tool.calls[0] == "move #4 planned"
        assert PendingMove(roadmap_id="T1.01", state=TicketState.PLANNED) not in BoardCacheFile(root).read().pending

    def test_a_refused_credential_names_the_adapter_and_how_to_set_it(
        self,
        root: Path,
        adapter_id: str,
        tool: StandInTool,
        console: TerminalConsole,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        tool.unauthorized = True

        outcome = asyncio.run(BoardMove(root, console=console, adapter=tool).move("T1.01", TicketState.RUNNING))

        lines = capsys.readouterr().out.splitlines()
        assert outcome == BoardMoveOutcome.PENDING
        assert len(lines) == 1
        assert adapter_id in lines[0]
        assert "hscaffold credentials set" in lines[0]
        assert BoardCacheFile(root).read().pending == [PendingMove(roadmap_id="T1.01", state=TicketState.RUNNING)]
