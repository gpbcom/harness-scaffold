from __future__ import annotations

from pathlib import Path
from typing import Callable, List

import pytest
from typer.testing import Result

from hscaffold.command.board.board import BoardCommand
from hscaffold.command.board.branches import BranchesCommand


class TestBoard:
    def test_the_group_help_lists_branches_and_prune(
        self, repository: Path, invoke: Callable[[List[str]], Result]
    ) -> None:
        result = invoke(["board", "--help"])
        assert result.exit_code == 0
        assert BranchesCommand.NAME in result.stdout
        assert BranchesCommand.PRUNE_NAME in result.stdout

    def test_the_group_has_its_help_text(self) -> None:
        assert BoardCommand.NAME == "board"
        assert BoardCommand.HELP

    @pytest.mark.parametrize("text", ["PRUNE_HELP", "DRY_RUN_HELP", "REBASE_LIVE_HELP", "FORCE_HELP"])
    def test_the_prune_help_texts_are_written(self, text: str) -> None:
        assert getattr(BranchesCommand, text)
