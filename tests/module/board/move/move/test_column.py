from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.move.enums import BoardMoveOutcome
from hscaffold.module.board.move.cache.cache import BoardCacheFile
from hscaffold.module.board.move.move import BoardMove
from tests.module.board.move.stand_in_tool import StandInTool


class TestColumn:
    def test_a_missing_column_makes_no_move_and_names_the_state_and_the_column(
        self,
        tmp_path: Path,
        adapter_id: str,
        make_root: Callable[..., Path],
        tool: StandInTool,
        console: TerminalConsole,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        root = make_root(tmp_path / "mapped", adapter_id, columns={"running": "Doing"})
        tool.missing = [TicketState.RUNNING]

        outcome = asyncio.run(BoardMove(root, console=console, adapter=tool).move("T1.01", TicketState.RUNNING))

        lines = capsys.readouterr().out.splitlines()
        assert outcome == BoardMoveOutcome.COLUMN_MISSING
        assert tool.calls == []
        assert BoardCacheFile(root).read().pending == []
        assert len(lines) == 1
        assert "running" in lines[0]
        assert "Doing" in lines[0]
