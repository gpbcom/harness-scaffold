from __future__ import annotations

# Standard library imports
import asyncio
import logging
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.git.github.github import GitHubAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.branch.branch import GitBranch
from hscaffold.model.extension.adapter.git.exception import SEGitHostRefusedError
from tests.extension.adapter.git.helpers import Pair, git


@pytest.fixture
def pair(tmp_path: Path) -> Pair:
    origin = tmp_path / "dossier é" / "origin.git"
    origin.mkdir(parents=True)
    git(origin, "init", "-q", "--bare")
    clone = tmp_path / "dossier é" / "clone répo"
    clone.mkdir()
    for arguments in (
        ["init", "-q"],
        ["config", "user.name", "Sample Author"],
        ["config", "user.email", "sample@example.com"],
        ["config", "core.autocrlf", "false"],
        ["remote", "add", "origin", str(origin)],
        ["checkout", "-q", "-b", "feature/x"],
    ):
        git(clone, *arguments)
    (clone / "README.md").write_text("# Sample\n", encoding="utf-8")
    git(clone, "add", "-A")
    git(clone, "commit", "-q", "-m", "Initial commit")
    return Pair(origin.resolve(), clone.resolve())


class TestGitHostPush:
    def test_a_pushed_branch_exists_on_the_remote(self, pair: Pair, git_config: GitConfig) -> None:
        asyncio.run(GitHubAdapter(git_config, folder=pair.clone).push_branch("feature/x"))
        assert git(pair.origin, "rev-parse", "--verify", "refs/heads/feature/x") == git(pair.clone, "rev-parse", "HEAD")

    def test_a_pushed_branch_has_its_upstream_set(self, pair: Pair, git_config: GitConfig) -> None:
        asyncio.run(GitHubAdapter(git_config, folder=pair.clone).push_branch("feature/x"))
        assert git(pair.clone, "rev-parse", "--abbrev-ref", "feature/x@{upstream}") == "origin/feature/x"

    def test_the_returned_branch_has_the_name_and_the_commit_of_the_local_branch(
        self, pair: Pair, git_config: GitConfig
    ) -> None:
        branch = asyncio.run(GitHubAdapter(git_config, folder=pair.clone).push_branch("feature/x"))
        assert isinstance(branch, GitBranch)
        assert branch.name == "feature/x"
        assert branch.commit == git(pair.clone, "rev-parse", "feature/x")

    def test_a_push_the_remote_refuses_is_a_refused_error(self, pair: Pair, git_config: GitConfig) -> None:
        hook = pair.origin / "hooks" / "pre-receive"
        hook.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8", newline="\n")
        hook.chmod(0o755)
        with pytest.raises(SEGitHostRefusedError) as raised:
            asyncio.run(GitHubAdapter(git_config, folder=pair.clone).push_branch("feature/x"))
        assert raised.value.adapter_id == "github"
        assert raised.value.operation == "push_branch"

    def test_a_folder_with_no_origin_is_a_refused_error(self, pair: Pair, git_config: GitConfig) -> None:
        git(pair.clone, "remote", "remove", "origin")
        with pytest.raises(SEGitHostRefusedError) as raised:
            asyncio.run(GitHubAdapter(git_config, folder=pair.clone).push_branch("feature/x"))
        assert raised.value.adapter_id == "github"
        assert raised.value.operation == "push_branch"

    def test_no_folder_uses_the_current_folder(
        self, pair: Pair, git_config: GitConfig, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.chdir(pair.clone)
        adapter = GitHubAdapter(git_config)
        assert adapter.folder == Path.cwd()
        asyncio.run(adapter.push_branch("feature/x"))
        assert git(pair.origin, "rev-parse", "--verify", "refs/heads/feature/x")

    def test_the_defaults_of_the_constants(self) -> None:
        assert (GitHubAdapter.GIT_REMOTE, GitHubAdapter.GIT_EXECUTABLE, GitHubAdapter.GIT_TIMEOUT_S) == (
            "origin",
            "git",
            120,
        )

    def test_a_push_logs_at_info(self, pair: Pair, git_config: GitConfig, caplog: pytest.LogCaptureFixture) -> None:
        with caplog.at_level(logging.DEBUG):
            asyncio.run(GitHubAdapter(git_config, folder=pair.clone).push_branch("feature/x"))
        assert [record for record in caplog.records if record.levelno == logging.INFO]

    def test_a_refusal_logs_at_error_before_it_raises(
        self, pair: Pair, git_config: GitConfig, caplog: pytest.LogCaptureFixture
    ) -> None:
        git(pair.clone, "remote", "remove", "origin")
        with caplog.at_level(logging.DEBUG), pytest.raises(SEGitHostRefusedError):
            asyncio.run(GitHubAdapter(git_config, folder=pair.clone).push_branch("feature/x"))
        assert [record for record in caplog.records if record.levelno == logging.ERROR]
