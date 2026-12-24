from __future__ import annotations

# Standard library imports
import asyncio
import subprocess
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.module.board.move.cache.cache import BoardCacheFile
from hscaffold.module.board.sync.sync import BoardSync
from tests.module.board.move.stand_in_tool import StandInTool


class TestClose:
    def _status(self, root: Path) -> str:
        status = subprocess.run(["git", "status", "--porcelain"], cwd=root, check=True, capture_output=True, text=True)
        return status.stdout

    def _sync(self, root: Path, tool: StandInTool) -> ExitCode:
        before = self._status(root)
        outcome = asyncio.run(BoardSync(root, console=TerminalConsole(), adapter=tool).sync())
        assert self._status(root) == before
        return outcome

    def _reopen(self, tool: StandInTool) -> None:
        tool.items["#4"] = tool.items["#4"].model_copy(update={"closed": False})

    def test_a_done_ticket_whose_item_is_open_is_closed(self, root: Path, tool: StandInTool) -> None:
        self._reopen(tool)

        outcome = self._sync(root, tool)

        assert outcome == ExitCode.SUCCESS
        assert tool.calls == ["close #4"]
        assert BoardCacheFile(root).read().is_closed("T1.01")

    def test_the_epic_then_the_phase_and_its_milestone_are_closed_once_their_tickets_are_merged(
        self, root: Path, tool: StandInTool, merge: Callable[..., None]
    ) -> None:
        merge(root, "T1.02", "T1.03")

        self._sync(root, tool)

        closes = [call for call in tool.calls if call.startswith("close")]
        assert closes == ["close #5", "close #6", "close #2"]
        assert BoardCacheFile(root).read().is_closed("E1.1")

        merge(root, "T1.04", "T1.05")
        tool.calls.clear()
        self._sync(root, tool)

        closes = [call for call in tool.calls if call.startswith("close")]
        assert closes == ["close #7", "close #8", "close #3", "close #1", "close-milestone P1"]
        assert BoardCacheFile(root).read().is_closed("P1")

    def test_no_item_is_closed_when_closing_is_switched_off(
        self, adapter_id: str, make_root: Callable[..., Path], tool: StandInTool
    ) -> None:
        root = make_root(adapter_id, close_done=False)
        self._reopen(tool)

        outcome = self._sync(root, tool)

        assert outcome == ExitCode.SUCCESS
        assert not [call for call in tool.calls if call.startswith("close")]
        assert not tool.items["#4"].closed

    def test_a_refused_close_leaves_the_item_done_and_the_next_sync_closes_it(
        self, root: Path, tool: StandInTool, capsys: pytest.CaptureFixture[str]
    ) -> None:
        self._reopen(tool)
        tool.refuse_close = True

        outcome = self._sync(root, tool)

        lines = [line for line in capsys.readouterr().out.splitlines() if "cannot be closed" in line]
        assert outcome == ExitCode.SUCCESS
        assert len(lines) == 1
        assert "T1.01" in lines[0]
        assert "It stays Done." in lines[0]
        assert not tool.items["#4"].closed

        tool.refuse_close = False
        self._sync(root, tool)

        assert tool.calls == ["close #4"]

    def test_a_merged_ticket_whose_prerequisite_is_not_done_stays_done_and_is_reported(
        self, root: Path, tool: StandInTool, merge: Callable[..., None], capsys: pytest.CaptureFixture[str]
    ) -> None:
        merge(root, "T1.05")

        self._sync(root, tool)

        lines = capsys.readouterr().out.splitlines()
        report = BoardSync.INCONSISTENT_LINE.format(ticket="T1.05", prerequisite="T1.02")
        assert len([line for line in lines if report in line]) == 1
        assert tool.items["#8"].column == TicketState.DONE
        tool.calls.clear()

        self._sync(root, tool)

        assert tool.calls == []
        assert tool.items["#8"].column == TicketState.DONE
        assert tool.items["#8"].closed
