from __future__ import annotations

# Standard library imports
import asyncio
from itertools import pairwise
from pathlib import Path
from typing import Callable

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.module.board.move.cache.cache import BoardCacheFile
from hscaffold.module.board.move.move import BoardMove
from hscaffold.module.board.move.pace.pace import WritePace
from tests.module.board.move.move.waiting.stand_in_paced import StandInPacedTool


class TestSpacing:
    def test_ten_waiting_tickets_are_all_made_ready_with_their_writes_spaced_out(
        self,
        tmp_path: Path,
        console: TerminalConsole,
        make_project: Callable[..., Path],
        make_paced_tool: Callable[..., StandInPacedTool],
    ) -> None:
        waiting = [f"T1.{number:02d}" for number in range(2, 12)]
        rows = [
            ("P1", BoardItemKind.PHASE, None, []),
            ("E1.1", BoardItemKind.EPIC, "P1", []),
            ("T1.01", BoardItemKind.TICKET, "E1.1", []),
            *[(roadmap_id, BoardItemKind.TICKET, "E1.1", ["T1.01"]) for roadmap_id in waiting],
        ]
        root = make_project(tmp_path / "project", rows, "github-projects")
        tool = make_paced_tool("github-projects", rows)
        pace = WritePace(writes_per_minute=600)

        asyncio.run(BoardMove(root, console=console, adapter=tool, pace=pace).move("T1.01", TicketState.DONE))

        cache = BoardCacheFile(root).read()
        assert [cache.state_of(roadmap_id) for roadmap_id in waiting] == [TicketState.READY] * 10
        assert cache.pending == []
        moves = [call for call in tool.calls if call.startswith("move ")]
        ready_calls = [f"move {tool.tool_id(roadmap_id)} ready" for roadmap_id in waiting]
        times_s = [time_s for call, time_s in zip(moves, tool.move_times_s, strict=True) if call in ready_calls]
        assert len(times_s) == 10
        gaps_s = [later - earlier for earlier, later in pairwise(times_s)]
        assert min(gaps_s) >= 0.1 - 0.02
