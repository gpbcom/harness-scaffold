from __future__ import annotations

from pathlib import Path
from typing import Callable, Dict, List

import pytest
from typer.testing import CliRunner, Result

from hscaffold.command.board.release import ReleaseCommand
from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.board.release.definition.exception import SEReleaseDefinitionPageUnreadable
from hscaffold.module.board.release.exception import SEReleaseVersionRefused
from tests.command.board.conftest import ENVIRONMENT
from tests.module.board.release.definition.listing.helpers import a_project, repository_state, write_page


class TestReleaseCommand:
    def _snapshot(self, root: Path) -> Dict[str, bytes]:
        return {
            str(path.relative_to(root)): path.read_bytes()
            for path in sorted(root.rglob("*"))
            if path.is_file() and ".git" not in path.relative_to(root).parts
        }

    def _invoke_as_agent(self, arguments: List[str]) -> Result:
        application = HscaffoldCommand().application()
        environment = {**ENVIRONMENT, "HSCAFFOLD_AGENT": "1"}
        return CliRunner().invoke(application, arguments, prog_name="hscaffold", env=environment, input="")

    def test_the_command_is_named_release(self) -> None:
        assert ReleaseCommand.NAME == "release"

    def test_the_help_texts_are_written(self) -> None:
        assert ReleaseCommand.HELP
        assert ReleaseCommand.VERSION_HELP
        assert ReleaseCommand.DRY_RUN_HELP
        assert ReleaseCommand.LOCAL_HELP

    def test_the_root_help_lists_release(self, repository: Path, invoke: Callable[[List[str]], Result]) -> None:
        result = invoke(["--help"])
        assert result.exit_code == 0
        assert ReleaseCommand.NAME in result.stdout

    def test_the_command_help_shows_the_version_and_dry_run_but_not_local(
        self, repository: Path, invoke: Callable[[List[str]], Result]
    ) -> None:
        result = invoke(["release", "--help"])
        assert result.exit_code == 0
        assert "VERSION" in result.stdout.upper()
        assert "--dry-run" in result.stdout
        assert "--local" not in result.stdout

    def test_a_version_below_the_latest_tag_is_refused_with_a_usage_error(
        self, repository: Path, invoke: Callable[[List[str]], Result], git: Callable[..., str]
    ) -> None:
        git(repository, "tag", "v0.1.0")
        result = invoke(["release", "0.0.0"])
        assert isinstance(result.exception, SEReleaseVersionRefused)
        assert result.exception.exit_code == ExitCode.USAGE
        assert "v0.1.0" in str(result.exception)

    def test_a_dry_run_prints_the_version_and_changes_nothing(
        self, repository: Path, invoke: Callable[[List[str]], Result], git: Callable[..., str]
    ) -> None:
        before = self._snapshot(repository)
        status = git(repository, "status", "--porcelain")
        result = invoke(["release", "--dry-run"])
        assert result.exit_code == 0
        assert "0.1.0" in result.stdout
        assert git(repository, "tag", "--list") == ""
        assert self._snapshot(repository) == before
        assert git(repository, "status", "--porcelain") == status

    def test_an_agent_is_refused_and_nothing_is_written(self, repository: Path, git: Callable[..., str]) -> None:
        before = self._snapshot(repository)
        result = self._invoke_as_agent(["release", "0.1.0"])
        assert result.exit_code == 1
        assert git(repository, "tag", "--list") == ""
        assert self._snapshot(repository) == before

    def test_the_list_help_is_written(self) -> None:
        assert ReleaseCommand.LIST_HELP

    def test_the_command_help_shows_the_list(self, repository: Path, invoke: Callable[[List[str]], Result]) -> None:
        result = invoke(["release", "--help"])
        assert result.exit_code == 0
        assert "--list" in result.stdout

    def test_a_list_without_the_page_says_no_release_is_defined(
        self, repository: Path, invoke: Callable[[List[str]], Result]
    ) -> None:
        before = self._snapshot(repository)
        result = invoke(["release", "--list"])
        assert result.exit_code == ExitCode.SUCCESS
        assert "No release is defined" in " ".join(result.stdout.split())
        assert self._snapshot(repository) == before

    def test_a_list_shows_each_release_to_an_agent_too(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        root = a_project(tmp_path, merged=["T1.01"])
        write_page(root, ["| 1.0.0 | Alpha | P1 | |"])
        monkeypatch.chdir(root)
        before = repository_state(root)
        result = self._invoke_as_agent(["release", "--list"])
        assert result.exit_code == ExitCode.SUCCESS
        assert {"1.0.0", "pending", "T1.02"} <= set(result.stdout.split())
        assert repository_state(root) == before

    def test_a_list_of_a_refused_page_fails(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, invoke: Callable[[List[str]], Result]
    ) -> None:
        root = a_project(tmp_path)
        write_page(root, ["| 1.0.0 | Alpha | P7 | |"])
        monkeypatch.chdir(root)
        before = repository_state(root)
        result = invoke(["release", "--list"])
        assert result.exit_code == ExitCode.FAILURE
        assert "P7" in result.stdout
        assert repository_state(root) == before

    def test_a_list_of_an_unreadable_page_is_a_usage_error(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, invoke: Callable[[List[str]], Result]
    ) -> None:
        root = a_project(tmp_path)
        write_page(root, []).write_bytes(b"\xff\xfe releases")
        monkeypatch.chdir(root)
        result = invoke(["release", "--list"])
        assert isinstance(result.exception, SEReleaseDefinitionPageUnreadable)
        assert result.exception.exit_code == ExitCode.USAGE
