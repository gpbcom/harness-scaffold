from __future__ import annotations

# Standard library imports
import asyncio
import subprocess
from pathlib import Path
from typing import Callable

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.board.move.enums import TicketStep
from hscaffold.module.board.move.move import BoardMove
from tests.module.board.move.stand_in_tool import StandInTool


class TestTracking:
    def _four_moves(self, root: Path, tool: StandInTool) -> None:
        move = BoardMove(root, console=TerminalConsole(), adapter=tool)
        for step in [TicketStep.PLAN_WRITTEN, TicketStep.RUN_STARTED, TicketStep.PULL_REQUEST_OPEN, TicketStep.MERGED]:
            asyncio.run(move.step("T1.01", step))

    def test_no_tracked_file_changes_and_the_board_file_keeps_its_bytes(self, root: Path, tool: StandInTool) -> None:
        board = root / ".hscaffold" / "board.json"
        before = board.read_bytes()

        self._four_moves(root, tool)

        status = subprocess.run(["git", "status", "--porcelain"], cwd=root, check=True, capture_output=True, text=True)
        assert status.stdout == ""
        assert board.read_bytes() == before

    def test_the_cache_file_has_lf_line_ends_and_the_same_bytes_on_two_fresh_repositories(
        self,
        tmp_path: Path,
        adapter_id: str,
        make_root: Callable[..., Path],
        make_tool: Callable[..., StandInTool],
    ) -> None:
        contents = []
        for name in ("first", "second"):
            root = make_root(tmp_path / name, adapter_id)
            self._four_moves(root, make_tool(adapter_id))
            contents.append((root / ".git" / "hscaffold" / "board-items.json").read_bytes())

        assert contents[0].endswith(b"\n")
        assert b"\r" not in contents[0]
        assert contents[0] == contents[1]
