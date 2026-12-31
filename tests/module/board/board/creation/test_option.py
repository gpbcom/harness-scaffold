from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.module.board.board.creation.creation import BoardCreation
from hscaffold.module.board.board.file.file import BoardFile
from tests.module.board.board.creation.stand_in_tool import StandInTool


class TestBoardCreationOption:
    def test_with_no_tool_the_stand_in_gets_no_call_and_nothing_is_written(
        self,
        tmp_path: Path,
        make_root: Callable[..., Path],
        console: TerminalConsole,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        root = make_root(tmp_path / "project", "none")
        tool = StandInTool()

        code = asyncio.run(BoardCreation(root, console=console, adapter=tool).create())

        assert code == ExitCode.SUCCESS
        assert tool.calls == []
        assert not BoardFile(root).path().exists()
        assert "roadmap stays in files" in " ".join(capsys.readouterr().out.split())

    def test_a_dry_run_writes_nothing_and_prints_the_counts_per_kind(
        self, root: Path, tool: StandInTool, console: TerminalConsole, capsys: pytest.CaptureFixture[str]
    ) -> None:
        code = asyncio.run(BoardCreation(root, dry_run=True, console=console, adapter=tool).create())

        output = " ".join(capsys.readouterr().out.split())
        assert code == ExitCode.SUCCESS
        assert tool.writes == []
        assert not BoardFile(root).path().exists()
        assert "2 phases, 3 epics and 6 tickets would be created" in output
