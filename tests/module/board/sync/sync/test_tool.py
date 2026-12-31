from __future__ import annotations

# Standard library imports
import asyncio
import inspect
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.module.board.exception import SEBoardConfigRefused, SEBoardModuleOff
from hscaffold.module.board.move.cache.cache import BoardCacheFile
from hscaffold.module.board.sync.exception import SEBoardSyncToolFailed
from hscaffold.module.board.sync.sync import BoardSync
from tests.module.board.move.stand_in_tool import StandInTool


class TestTool:
    def _line(self, console: TerminalConsole, kind: LineKind, text: str) -> str:
        return f"{console.theme.badge(kind, console.probe.is_plain())} {text}"

    def test_without_a_tool_one_line_says_no_card_is_moved(
        self,
        make_root: Callable[..., Path],
        tool: StandInTool,
        console: TerminalConsole,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        root = make_root("none")

        outcome = asyncio.run(BoardSync(root, console=console, adapter=tool).sync())

        assert outcome == ExitCode.SUCCESS
        assert capsys.readouterr().out.splitlines() == [
            self._line(console, LineKind.INFORMATION, BoardSync.NO_TOOL_LINE)
        ]
        assert tool.calls == []
        assert not BoardCacheFile(root).path().exists()

    def test_a_tool_that_cannot_be_reached_moves_and_writes_nothing(
        self, root: Path, tool: StandInTool, console: TerminalConsole
    ) -> None:
        tool.unreachable = True

        with pytest.raises(SEBoardSyncToolFailed) as raised:
            asyncio.run(BoardSync(root, console=console, adapter=tool).sync())

        assert tool.ID in raised.value.cause
        assert tool.calls == []
        assert not BoardCacheFile(root).path().exists()

    def test_a_refused_credential_says_how_to_set_it(
        self, root: Path, tool: StandInTool, console: TerminalConsole
    ) -> None:
        tool.unauthorized = True

        with pytest.raises(SEBoardSyncToolFailed) as raised:
            asyncio.run(BoardSync(root, console=console, adapter=tool).sync())

        assert "hscaffold credentials set" in raised.value.action
        assert tool.calls == []
        assert not BoardCacheFile(root).path().exists()

    def test_a_project_with_the_board_module_off_is_refused(
        self, adapter_id: str, make_root: Callable[..., Path], tool: StandInTool, console: TerminalConsole
    ) -> None:
        root = make_root(adapter_id, board=False)

        with pytest.raises(SEBoardModuleOff):
            asyncio.run(BoardSync(root, console=console, adapter=tool).sync())

        assert tool.calls == []

    def test_a_folder_without_a_configuration_is_refused(
        self, tmp_path: Path, tool: StandInTool, console: TerminalConsole
    ) -> None:
        with pytest.raises(SEBoardConfigRefused):
            asyncio.run(BoardSync(tmp_path, console=console, adapter=tool).sync())

        assert tool.calls == []

    def test_a_board_with_no_item_gets_one_warning(
        self, root: Path, tool: StandInTool, console: TerminalConsole, capsys: pytest.CaptureFixture[str]
    ) -> None:
        (root / ".hscaffold" / "board.json").unlink()

        outcome = asyncio.run(BoardSync(root, console=console, adapter=tool).sync())

        assert outcome == ExitCode.SUCCESS
        assert capsys.readouterr().out.splitlines() == [self._line(console, LineKind.WARNING, BoardSync.EMPTY_LINE)]
        assert tool.calls == []

    def test_the_sync_calls_the_project_tool_without_a_worker_thread(self) -> None:
        module = inspect.getmodule(BoardSync)

        assert module is not None
        assert "to_thread" not in inspect.getsource(module)
