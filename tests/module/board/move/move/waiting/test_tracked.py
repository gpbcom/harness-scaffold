from __future__ import annotations

# Standard library imports
import asyncio
import subprocess
from pathlib import Path
from typing import Callable, List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.move.enums import BoardMoveOutcome
from hscaffold.module.board.move.cache.cache import BoardCacheFile
from hscaffold.module.board.move.move import BoardMove
from tests.module.board.move.move.waiting.stand_in_paced import StandInPacedTool


class TestTracked:
    def test_a_move_that_unblocks_waiting_tickets_changes_no_tracked_file(
        self, root: Path, tool: StandInPacedTool, console: TerminalConsole
    ) -> None:
        asyncio.run(BoardMove(root, console=console, adapter=tool).move("T1.01", TicketState.DONE))

        status = subprocess.run(["git", "status", "--porcelain"], cwd=root, check=True, capture_output=True, text=True)
        assert BoardCacheFile(root).read().state_of("T1.02") == TicketState.READY
        assert status.stdout == ""

    def test_with_no_project_tool_a_done_ticket_makes_no_call_and_prints_nothing(
        self,
        tmp_path: Path,
        rows: List[Tuple],
        console: TerminalConsole,
        make_project: Callable[..., Path],
        make_paced_tool: Callable[..., StandInPacedTool],
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        root = make_project(tmp_path / "bare", rows, "none")
        tool = make_paced_tool("github-projects", rows)

        outcome = asyncio.run(BoardMove(root, console=console, adapter=tool).move("T1.01", TicketState.DONE))

        assert outcome == BoardMoveOutcome.NO_TOOL
        assert tool.calls == []
        assert capsys.readouterr().out == ""
