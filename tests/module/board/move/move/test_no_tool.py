from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.board.move.enums import BoardMoveOutcome, TicketStep
from hscaffold.module.board.move.move import BoardMove
from tests.module.board.move.stand_in_tool import StandInTool


class TestNoTool:
    @pytest.mark.parametrize(
        ("tool_name", "board", "expected"),
        [("none", True, BoardMoveOutcome.NO_TOOL), ("jira", False, BoardMoveOutcome.OFF)],
    )
    def test_without_a_tool_or_the_module_nothing_is_called_printed_or_written(
        self,
        tmp_path: Path,
        make_root: Callable[..., Path],
        make_tool: Callable[..., StandInTool],
        console: TerminalConsole,
        capsys: pytest.CaptureFixture[str],
        tool_name: str,
        board: bool,
        expected: BoardMoveOutcome,
    ) -> None:
        root = make_root(tmp_path / "project", tool_name, board=board)
        tool = make_tool("jira")

        outcome = asyncio.run(BoardMove(root, console=console, adapter=tool).step("T1.01", TicketStep.PLAN_WRITTEN))

        assert outcome == expected
        assert capsys.readouterr().out == ""
        assert tool.calls == []
        assert not (root / ".git" / "hscaffold" / "board-items.json").exists()
