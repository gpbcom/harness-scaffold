from __future__ import annotations

from pathlib import Path
from typing import Callable, List

import pytest
from typer.testing import Result

from hscaffold.command.board.publish import PublishCommand
from hscaffold.module.board.publication.exception import SEPublicationBranchRefused
from tests.command.board.conftest import LIVE_BRANCH


class TestPublishCommand:
    def _bare_remote(self, repository: Path, folder: Path, git: Callable[..., str]) -> Path:
        remote = folder / "remote.git"
        git(repository, "init", "-q", "--bare", str(remote))
        git(repository, "remote", "add", "origin", str(remote))
        return remote

    def _heads(self, remote: Path, git: Callable[..., str]) -> List[str]:
        return git(remote, "for-each-ref", "--format=%(refname:short)", "refs/heads").split()

    def test_the_command_is_named_publish(self) -> None:
        assert PublishCommand.NAME == "publish"

    @pytest.mark.parametrize("text", ["HELP", "TITLE_HELP", "BODY_FILE_HELP"])
    def test_the_help_texts_are_written(self, text: str) -> None:
        assert getattr(PublishCommand, text)

    def test_the_group_help_lists_publish(self, repository: Path, invoke: Callable[[List[str]], Result]) -> None:
        result = invoke(["board", "--help"])
        assert result.exit_code == 0
        assert PublishCommand.NAME in result.stdout

    @pytest.mark.parametrize("option", ["--title", "--body-file"])
    def test_the_command_help_shows_its_options(
        self, repository: Path, invoke: Callable[[List[str]], Result], option: str
    ) -> None:
        result = invoke(["board", "publish", "--help"])
        assert result.exit_code == 0
        assert option in result.stdout

    @pytest.mark.parametrize(
        "switch",
        [["switch", "-q", "main"], ["switch", "-q", "-c", "wip/x"]],
        ids=["main", "outside-the-gitflow-prefixes"],
    )
    def test_a_branch_that_cannot_be_published_is_refused_and_nothing_is_pushed(
        self,
        repository: Path,
        tmp_path: Path,
        invoke: Callable[[List[str]], Result],
        git: Callable[..., str],
        switch: List[str],
    ) -> None:
        remote = self._bare_remote(repository, tmp_path, git)
        git(repository, *switch)
        result = invoke(["board", "publish"])
        assert result.exit_code != 0
        assert isinstance(result.exception, SEPublicationBranchRefused)
        assert self._heads(remote, git) == []

    def test_a_repository_without_a_remote_pushes_nothing_and_succeeds(
        self, repository: Path, invoke: Callable[[List[str]], Result], git: Callable[..., str]
    ) -> None:
        git(repository, "switch", "-q", LIVE_BRANCH)
        result = invoke(["board", "publish"])
        assert result.exit_code == 0
        assert "Nothing is pushed" in result.output

    def test_plain_git_pushes_the_branch_and_prints_the_merge_commands(
        self, repository: Path, tmp_path: Path, invoke: Callable[[List[str]], Result], git: Callable[..., str]
    ) -> None:
        remote = self._bare_remote(repository, tmp_path, git)
        git(repository, "switch", "-q", LIVE_BRANCH)
        result = invoke(["board", "publish"])
        assert result.exit_code == 0
        assert LIVE_BRANCH in self._heads(remote, git)
        assert git(remote, "rev-parse", LIVE_BRANCH) == git(repository, "rev-parse", LIVE_BRANCH)
        assert "No pull request" in result.output
        assert f"git merge --no-ff {LIVE_BRANCH}" in result.output
