from __future__ import annotations

import os
from pathlib import Path
from typing import Callable, List

import pytest
from typer.testing import Result

from hscaffold.core.exception.enums import ExitCode
from tests.command.ticket.helpers import init_repository
from tests.module.ticket.run.helpers import git


class TestTicketSetup:
    @pytest.fixture
    def clone(self, project: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
        monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
        init_repository(project)
        folder = tmp_path / "clone"
        git(tmp_path, "clone", "-q", str(project), str(folder))
        monkeypatch.chdir(folder)
        return folder

    def test_setup_turns_on_the_git_hooks_of_a_fresh_clone(
        self, clone: Path, invoke: Callable[[List[str]], Result]
    ) -> None:
        result = invoke(["ticket", "setup"])

        assert result.exit_code == ExitCode.SUCCESS, result.output
        assert git(clone, "config", "core.hooksPath") == ".githooks"
        assert (clone / ".githooks" / "pre-commit").is_file()
        assert (clone / ".githooks" / "pre-push").is_file()
