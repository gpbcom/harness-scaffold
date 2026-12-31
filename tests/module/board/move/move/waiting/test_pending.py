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
from hscaffold.module.board.move.cache.cache import BoardCacheFile
from hscaffold.module.board.move.move import BoardMove
from tests.module.board.move.move.waiting.stand_in_paced import StandInPacedTool


class TestPending:
    def test_a_refused_waiting_move_keeps_it_and_the_later_ones_pending_and_prints_one_line(
        self, root: Path, tool: StandInPacedTool, console: TerminalConsole, capsys: pytest.CaptureFixture[str]
    ) -> None:
        tool.refused_ids = [tool.tool_id("T1.02")]

        asyncio.run(BoardMove(root, console=console, adapter=tool).move("T1.01", TicketState.DONE))

        lines = [line for line in capsys.readouterr().out.splitlines() if "pending" in line]
        assert BoardCacheFile(root).read().pending == [
            PendingMove(roadmap_id="T1.02", state=TicketState.READY),
            PendingMove(roadmap_id="T1.03", state=TicketState.READY),
        ]
        assert len(lines) == 1
        assert "T1.02" in lines[0]
        assert "T1.03" in lines[0]
        assert tool.moves_of("T1.03") == []

    def test_the_next_move_replays_the_pending_waiting_moves(
        self, root: Path, tool: StandInPacedTool, console: TerminalConsole
    ) -> None:
        move = BoardMove(root, console=console, adapter=tool)
        tool.refused_ids = [tool.tool_id("T1.02")]
        asyncio.run(move.move("T1.01", TicketState.DONE))
        tool.refused_ids = []

        asyncio.run(move.move("T1.06", TicketState.PLANNED))

        cache = BoardCacheFile(root).read()
        assert cache.state_of("T1.02") == TicketState.READY
        assert cache.state_of("T1.03") == TicketState.READY
        assert cache.pending == []
