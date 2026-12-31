from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Callable

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.module.board.board.creation.creation import BoardCreation
from hscaffold.module.board.board.file.file import BoardFile
from hscaffold.module.board.move.move import BoardMove
from hscaffold.module.board.sync.sync import BoardSync
from tests.module.board.move.stand_in_tool import StandInTool


class TestBoardParity:
    def _item(self, tool: StandInTool, roadmap_id: str) -> BoardItem:
        (found,) = [item for item in tool.items.values() if item.roadmap_id == roadmap_id]
        return found

    def test_a_ticket_card_moves_with_its_epic_and_phase(
        self, created_board: Path, board_tool: StandInTool, console: TerminalConsole
    ) -> None:
        """Proves the parity row of ``TKT-17``."""
        asyncio.run(BoardMove(created_board, console=console, adapter=board_tool).move("T1.01", TicketState.RUNNING))

        for roadmap_id in ("T1.01", "E1.1", "P1"):
            assert self._item(board_tool, roadmap_id).column == TicketState.RUNNING

    def test_the_board_holds_every_phase_epic_and_ticket_once(
        self, created_board: Path, board_tool: StandInTool, console: TerminalConsole
    ) -> None:
        """Proves the parity rows of ``TKT-17`` and ``board-bootstrap``."""
        first = sorted(item.roadmap_id for item in board_tool.items.values())

        again = BoardCreation(created_board, console=console, adapter=board_tool)
        asyncio.run(again.create())

        assert len(first) == 11
        assert again.created == 0
        assert sorted(item.roadmap_id for item in board_tool.items.values()) == first
        assert sorted(record.roadmap_id for record in BoardFile(created_board).read().items) == first

    def test_a_dry_run_of_the_creation_writes_nothing(
        self, board_project: Path, board_tool: StandInTool, console: TerminalConsole
    ) -> None:
        """Proves the parity row of ``board-bootstrap``."""
        asyncio.run(BoardCreation(board_project, True, console=console, adapter=board_tool).create())

        assert board_tool.items == {}
        assert not BoardFile(board_project).path().exists()

    def test_a_sync_puts_every_card_in_the_column_the_repository_gives(
        self,
        created_board: Path,
        board_tool: StandInTool,
        console: TerminalConsole,
        git: Callable[..., str],
        commit: Callable[[Path, str, str], None],
    ) -> None:
        """Proves the parity row of ``.claude/scripts/github/board.py``."""
        git(created_board, "switch", "-q", "develop")
        commit(created_board, "first.txt", "T1.01: Finish the repository")
        before = git(created_board, "status", "--porcelain")

        outcome = asyncio.run(BoardSync(created_board, console=console, adapter=board_tool).sync())

        assert outcome == ExitCode.SUCCESS
        assert self._item(board_tool, "T1.01").column == TicketState.DONE
        assert self._item(board_tool, "T1.02").column == TicketState.READY
        assert self._item(board_tool, "T2.02").column == TicketState.BACKLOG
        assert git(created_board, "status", "--porcelain") == before

    def test_a_title_changed_in_the_roadmap_reaches_the_board(
        self, created_board: Path, board_tool: StandInTool, console: TerminalConsole
    ) -> None:
        """Proves the parity row of ``board-refresh``."""
        asyncio.run(BoardSync(created_board, console=console, adapter=board_tool).sync())
        column = self._item(board_tool, "T1.01").column
        (page,) = (created_board / "docs/specs/00-vision/roadmap/phases").glob("01-*.md")
        text = page.read_text(encoding="utf-8")
        page.write_text(text.replace("| T1.01 Repository |", "| T1.01 Workspace |"), encoding="utf-8")

        asyncio.run(BoardCreation(created_board, console=console, adapter=board_tool).create())

        assert self._item(board_tool, "T1.01").column == column
        asyncio.run(BoardSync(created_board, console=console, adapter=board_tool).sync())
        assert "Workspace" in self._item(board_tool, "T1.01").title
