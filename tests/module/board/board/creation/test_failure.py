from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.module.board.board.creation.creation import BoardCreation
from hscaffold.module.board.board.exception import (
    SEBoardCreationRoadmapMalformed,
    SEBoardCreationRoadmapMissing,
    SEBoardCreationToolFailed,
    SEBoardCreationToolRefused,
)
from hscaffold.module.board.board.file.file import BoardFile
from tests.module.board.board.creation.stand_in_tool import StandInTool


class TestBoardCreationFailure:
    def test_a_tool_that_fails_keeps_the_items_made_and_the_next_run_makes_the_rest(
        self,
        root: Path,
        adapter_id: str,
        make_tool: Callable[..., StandInTool],
        console: TerminalConsole,
    ) -> None:
        failing = make_tool(adapter_id, fail_on_create=4)

        with pytest.raises(SEBoardCreationToolFailed):
            asyncio.run(BoardCreation(root, console=console, adapter=failing).create())

        kept = [record.roadmap_id for record in BoardFile(root).read().items]
        assert kept == ["P1", "P2", "E1.1"]
        working = make_tool(adapter_id)
        asyncio.run(BoardCreation(root, console=console, adapter=working).create())
        assert working.writes.count("create_item") == 8
        assert len(BoardFile(root).read().items) == 11

    def test_a_project_with_no_phase_page_is_refused_and_nothing_is_written(
        self,
        tmp_path: Path,
        make_root: Callable[..., Path],
        make_tool: Callable[..., StandInTool],
        console: TerminalConsole,
    ) -> None:
        root = make_root(tmp_path / "project", "github-projects", roadmap=False)
        tool = make_tool()

        with pytest.raises(SEBoardCreationRoadmapMissing):
            asyncio.run(BoardCreation(root, console=console, adapter=tool).create())

        assert tool.writes == []

    def test_an_unknown_prerequisite_is_refused_and_nothing_is_created(
        self,
        tmp_path: Path,
        make_root: Callable[..., Path],
        make_tool: Callable[..., StandInTool],
        console: TerminalConsole,
    ) -> None:
        root = make_root(tmp_path / "project", "github-projects", unknown_prerequisite=True)
        tool = make_tool()

        with pytest.raises(SEBoardCreationRoadmapMalformed):
            asyncio.run(BoardCreation(root, console=console, adapter=tool).create())

        assert tool.writes == []
        assert not BoardFile(root).path().exists()

    def test_a_refused_access_names_the_credentials_command_and_creates_nothing(
        self,
        root: Path,
        adapter_id: str,
        make_tool: Callable[..., StandInTool],
        console: TerminalConsole,
    ) -> None:
        tool = make_tool(adapter_id, refuse_access=True)

        with pytest.raises(SEBoardCreationToolRefused) as raised:
            asyncio.run(BoardCreation(root, console=console, adapter=tool).create())

        assert "hscaffold credentials set" in raised.value.action
        assert tool.writes == []
        assert not BoardFile(root).path().exists()
