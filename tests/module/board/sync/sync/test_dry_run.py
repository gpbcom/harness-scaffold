from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.module.board.move.cache.cache import BoardCacheFile
from hscaffold.module.board.sync.exception import SEBoardSyncToolFailed
from hscaffold.module.board.sync.sync import BoardSync
from tests.module.board.move.stand_in_tool import StandInTool


class TestDryRun:
    def test_the_moves_and_closes_are_printed_and_none_is_made(
        self, root: Path, tool: StandInTool, console: TerminalConsole, capsys: pytest.CaptureFixture[str]
    ) -> None:
        tool.items["#7"] = tool.items["#7"].model_copy(update={"column": TicketState.RUNNING})
        tool.items["#4"] = tool.items["#4"].model_copy(update={"closed": False})
        before = dict(tool.items)

        outcome = asyncio.run(BoardSync(root, dry_run=True, console=console, adapter=tool).sync())

        output = capsys.readouterr().out
        assert outcome == ExitCode.SUCCESS
        assert "Would move T1.04 from running to ready." in output
        assert BoardSync.DRY_CLOSE_LINE.format(item="T1.01") in output
        assert BoardSync.DRY_RUN_LINE.format(moves=1, closes=1) in output
        assert tool.calls == []
        assert tool.items == before
        assert not BoardCacheFile(root).path().exists()

    def test_a_tool_that_cannot_be_reached_fails_the_dry_run(
        self, root: Path, tool: StandInTool, console: TerminalConsole
    ) -> None:
        tool.unreachable = True

        with pytest.raises(SEBoardSyncToolFailed):
            asyncio.run(BoardSync(root, dry_run=True, console=console, adapter=tool).sync())

        assert not BoardCacheFile(root).path().exists()
