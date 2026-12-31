from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.git.github.github import GitHubAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.branch.branch import GitBranch
from hscaffold.model.extension.adapter.git.exception import SEGitHostRefusedError, SEGitHostReservedError
from tests.extension.adapter.git.helpers import Pair, git


class TestGitHubLease:
    @pytest.fixture
    def pair(self, tmp_path: Path) -> Pair:
        origin = tmp_path / "dossier é" / "origin.git"
        origin.mkdir(parents=True)
        git(origin, "init", "-q", "--bare")
        clone = tmp_path / "dossier é" / "clone répo"
        clone.mkdir()
        git(clone, "init", "-q")
        self._identify(clone)
        git(clone, "remote", "add", "origin", str(origin))
        git(clone, "checkout", "-q", "-b", "feature/x")
        self._commit(clone, "first")
        git(clone, "push", "-q", "origin", "feature/x")
        return Pair(origin.resolve(), clone.resolve())

    def _identify(self, folder: Path) -> None:
        git(folder, "config", "user.name", "Sample Author")
        git(folder, "config", "user.email", "sample@example.com")
        git(folder, "config", "core.autocrlf", "false")

    def _commit(self, folder: Path, name: str) -> str:
        (folder / f"{name}.txt").write_text(f"{name}\n", encoding="utf-8")
        git(folder, "add", "-A")
        git(folder, "commit", "-q", "-m", name)
        return git(folder, "rev-parse", "HEAD")

    def _remote_commit(self, pair: Pair) -> str:
        return git(pair.origin, "rev-parse", "refs/heads/feature/x")

    def test_a_lease_on_a_commit_the_remote_has_left_is_refused_and_changes_nothing(
        self, pair: Pair, git_config: GitConfig, tmp_path: Path
    ) -> None:
        lease = self._remote_commit(pair)
        other = tmp_path / "other"
        git(tmp_path, "clone", "-q", "--branch", "feature/x", str(pair.origin), str(other))
        self._identify(other)
        moved = self._commit(other, "theirs")
        git(other, "push", "-q", "origin", "feature/x")
        self._commit(pair.clone, "ours")
        with pytest.raises(SEGitHostRefusedError) as raised:
            asyncio.run(GitHubAdapter(git_config, folder=pair.clone).push_branch("feature/x", lease))
        assert "moved" in raised.value.cause
        assert self._remote_commit(pair) == moved

    def test_a_lease_that_matches_pushes_the_new_commits_on_top(self, pair: Pair, git_config: GitConfig) -> None:
        lease = self._remote_commit(pair)
        self._commit(pair.clone, "second")
        head = self._commit(pair.clone, "third")
        branch = asyncio.run(GitHubAdapter(git_config, folder=pair.clone).push_branch("feature/x", lease))
        assert branch == GitBranch(name="feature/x", commit=head)
        assert self._remote_commit(pair) == head

    def test_a_branch_that_no_longer_contains_the_lease_is_refused_and_the_remote_not_rewritten(
        self, pair: Pair, git_config: GitConfig
    ) -> None:
        first = self._remote_commit(pair)
        lease = self._commit(pair.clone, "second")
        git(pair.clone, "push", "-q", "origin", "feature/x")
        git(pair.clone, "reset", "-q", "--hard", first)
        self._commit(pair.clone, "rebased")
        with pytest.raises(SEGitHostRefusedError) as raised:
            asyncio.run(GitHubAdapter(git_config, folder=pair.clone).push_branch("feature/x", lease))
        assert "rewrite" in raised.value.cause
        assert self._remote_commit(pair) == lease

    @pytest.mark.parametrize("branch", ["main", "develop"])
    def test_a_lease_push_to_a_long_lived_branch_is_reserved(
        self, pair: Pair, git_config: GitConfig, branch: str
    ) -> None:
        lease = self._remote_commit(pair)
        git(pair.clone, "branch", branch)
        with pytest.raises(SEGitHostReservedError):
            asyncio.run(GitHubAdapter(git_config, folder=pair.clone).push_branch(branch, lease))
        assert git(pair.origin, "for-each-ref", "--format=%(refname)") == "refs/heads/feature/x"
