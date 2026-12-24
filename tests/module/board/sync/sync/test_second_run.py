from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.module.board.move.cache.cache import BoardCacheFile
from hscaffold.module.board.sync.sync import BoardSync
from tests.module.board.move.stand_in_tool import StandInTool


class TestSecondRun:
    def test_the_second_run_on_a_board_edited_by_hand_changes_nothing(
        self, root: Path, tool: StandInTool, console: TerminalConsole, capsys: pytest.CaptureFixture[str]
    ) -> None:
        tool.items["#7"] = tool.items["#7"].model_copy(update={"column": TicketState.RUNNING})
        tool.items["#6"] = tool.items["#6"].model_copy(update={"column": TicketState.BACKLOG})
        tool.items["#4"] = tool.items["#4"].model_copy(update={"closed": False})
        asyncio.run(BoardSync(root, console=console, adapter=tool).sync())
        assert sorted(tool.calls) == ["close #4", "move #6 planned", "move #7 ready"]
        path = BoardCacheFile(root).path()
        content = path.read_bytes()
        modified_ns = path.stat().st_mtime_ns
        tool.calls.clear()
        capsys.readouterr()

        outcome = asyncio.run(BoardSync(root, console=console, adapter=tool).sync())

        assert outcome == ExitCode.SUCCESS
        assert tool.calls == []
        assert path.read_bytes() == content
        assert path.stat().st_mtime_ns == modified_ns
        assert "0 moved, 0 closed, 0 pending" in capsys.readouterr().out

    @pytest.mark.parametrize("damaged", [None, "{ not json"], ids=["deleted", "damaged"])
    def test_a_lost_cache_is_rebuilt_from_the_repository_and_the_tool(
        self, root: Path, tool: StandInTool, console: TerminalConsole, damaged: Optional[str]
    ) -> None:
        path = BoardCacheFile(root).path()
        asyncio.run(BoardSync(root, console=console, adapter=tool).sync())
        if damaged is None:
            path.unlink()
        else:
            path.write_text(damaged, encoding="utf-8")

        outcome = asyncio.run(BoardSync(root, console=console, adapter=tool).sync())

        cache = BoardCacheFile(root).read()
        assert outcome == ExitCode.SUCCESS
        assert tool.calls == []
        assert {entry.roadmap_id: entry.column for entry in cache.entries} == {
            "P1": TicketState.RUNNING,
            "E1.1": TicketState.RUNNING,
            "E1.2": TicketState.READY,
            "T1.01": TicketState.DONE,
            "T1.02": TicketState.IN_REVIEW,
            "T1.03": TicketState.PLANNED,
            "T1.04": TicketState.READY,
            "T1.05": TicketState.BACKLOG,
        }
        assert cache.is_closed("T1.01")
