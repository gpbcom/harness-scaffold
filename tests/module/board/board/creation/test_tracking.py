from __future__ import annotations

# Standard library imports
import asyncio
import subprocess
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.module.board.board.creation.creation import BoardCreation
from hscaffold.module.board.board.file.file import BoardFile
from tests.core.git.sample_repository import SampleRepository
from tests.module.board.board.creation.stand_in_tool import StandInTool


class TestBoardCreationTracking:
    def _git(self, root: Path, *arguments: str) -> str:
        done = subprocess.run(["git", *arguments], cwd=root, check=True, capture_output=True, text=True)
        return done.stdout

    def test_only_the_board_file_changes_and_no_token_is_written_or_printed(
        self,
        tmp_path: Path,
        adapter_id: str,
        make_root: Callable[..., Path],
        make_tool: Callable[..., StandInTool],
        console: TerminalConsole,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        root = SampleRepository().create(tmp_path)
        make_root(root, adapter_id)
        self._git(root, "add", "-A")
        self._git(root, "commit", "-q", "-m", "Roadmap and configuration")
        tool = make_tool(adapter_id)

        asyncio.run(BoardCreation(root, console=console, adapter=tool).create())

        status = self._git(root, "status", "--porcelain", "--untracked-files=all").splitlines()
        assert status == ["?? .hscaffold/board.json"]
        captured = capsys.readouterr()
        assert tool.token not in BoardFile(root).path().read_text(encoding="utf-8")
        assert tool.token not in captured.out + captured.err

    def test_the_board_file_has_no_carriage_return_and_is_the_same_for_every_tool(
        self,
        tmp_path: Path,
        make_root: Callable[..., Path],
        make_tool: Callable[..., StandInTool],
        console: TerminalConsole,
    ) -> None:
        contents = []
        for adapter_id in ("github-projects", "jira", "gitlab"):
            root = make_root(tmp_path / adapter_id, adapter_id)
            asyncio.run(BoardCreation(root, console=console, adapter=make_tool(adapter_id)).create())
            contents.append(BoardFile(root).path().read_bytes())

        assert all(b"\r" not in content for content in contents)
        assert contents[0] == contents[1] == contents[2]
