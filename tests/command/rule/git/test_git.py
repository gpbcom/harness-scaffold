from __future__ import annotations

import os
from pathlib import Path
from typing import List

import pytest
from typer.testing import CliRunner, Result

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.core.exception.enums import ExitCode
from tests.command.ticket.helpers import init_repository
from tests.module.ticket.run.helpers import git

ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}


class TestGitHookCommand:
    @pytest.fixture
    def repository(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
        monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
        monkeypatch.delenv("HSCAFFOLD_GITFLOW_BYPASS", raising=False)
        (tmp_path / "notes.md").write_text("# Notes\n", encoding="utf-8")
        init_repository(tmp_path)
        monkeypatch.chdir(tmp_path)
        return tmp_path

    def _invoke(self, arguments: List[str], stdin: str = "") -> Result:
        application = HscaffoldCommand().application()
        return CliRunner().invoke(application, arguments, prog_name="hscaffold", env=ENVIRONMENT, input=stdin)

    def _push_line(self, repository: Path, branch: str) -> str:
        sha = git(repository, "rev-parse", "HEAD")
        return f"refs/heads/{branch} {sha} refs/heads/{branch} {'0' * len(sha)}\n"

    def test_a_push_to_develop_is_refused(self, repository: Path) -> None:
        result = self._invoke(["git-hook", "pre-push"], stdin=self._push_line(repository, "develop"))

        assert "No such command" not in result.output
        assert result.exit_code == ExitCode.USAGE, result.output

    def test_a_push_of_a_feature_branch_with_the_arguments_of_git_is_allowed(self, repository: Path) -> None:
        git(repository, "switch", "-q", "-c", "feature/x")

        result = self._invoke(
            ["git-hook", "pre-push", "origin", "https://example.com/demo.git"],
            stdin=self._push_line(repository, "feature/x"),
        )

        assert result.exit_code == ExitCode.SUCCESS, result.output

    def test_a_commit_on_a_feature_branch_is_allowed(self, repository: Path) -> None:
        git(repository, "switch", "-q", "-c", "feature/x")

        result = self._invoke(["git-hook", "pre-commit"])

        assert result.exit_code == ExitCode.SUCCESS, result.output

    def test_an_unknown_hook_name_is_refused(self, repository: Path) -> None:
        result = self._invoke(["git-hook", "no-such-hook"])

        assert "No such command" not in result.output
        assert result.exit_code == ExitCode.USAGE, result.output
