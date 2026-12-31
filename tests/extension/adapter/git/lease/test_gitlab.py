from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.git.gitlab.gitlab import GitLabAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.branch.branch import GitBranch
from hscaffold.model.extension.adapter.git.exception import SEGitHostRefusedError, SEGitHostReservedError
from tests.extension.adapter.git.helpers import Pair, git

BRANCH = "feature/x"


class TestGitLabLease:
    def _clone(self, origin: Path, folder: Path) -> Path:
        folder.mkdir()
        for arguments in (
            ["init", "-q"],
            ["config", "user.name", "Sample Author"],
            ["config", "user.email", "sample@example.com"],
            ["config", "commit.gpgsign", "false"],
            ["config", "core.autocrlf", "false"],
            ["remote", "add", "origin", str(origin)],
        ):
            git(folder, *arguments)
        return folder.resolve()

    def _commit(self, folder: Path, name: str) -> str:
        (folder / name).write_text(f"{name}\n", encoding="utf-8")
        git(folder, "add", "-A")
        git(folder, "commit", "-q", "-m", name)
        return git(folder, "rev-parse", "HEAD")

    def _remote(self, pair: Pair) -> str:
        return git(pair.origin, "rev-parse", "--verify", f"refs/heads/{BRANCH}")

    def _adapter(self) -> GitLabAdapter:
        return GitLabAdapter(GitConfig.model_validate({"host": "gitlab", "repository": "hscaffold/demo"}))

    @pytest.fixture
    def pair(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Pair:
        origin = tmp_path / "dossier é" / "origin.git"
        origin.mkdir(parents=True)
        git(origin, "init", "-q", "--bare")
        clone = self._clone(origin.resolve(), tmp_path / "dossier é" / "clone répo")
        git(clone, "checkout", "-q", "-b", BRANCH)
        self._commit(clone, "first")
        git(clone, "push", "-q", "origin", BRANCH)
        monkeypatch.chdir(clone)
        return Pair(origin.resolve(), clone)

    def test_a_matching_lease_pushes_the_new_commits(self, pair: Pair) -> None:
        lease = self._remote(pair)
        head = self._commit(pair.clone, "second")

        pushed = asyncio.run(self._adapter().push_branch(BRANCH, lease))

        assert pushed == GitBranch(name=BRANCH, commit=head)
        assert self._remote(pair) == head

    def test_a_moved_remote_is_refused_and_nothing_is_overwritten(self, pair: Pair, tmp_path: Path) -> None:
        lease = self._remote(pair)
        other = self._clone(pair.origin, tmp_path / "other")
        git(other, "fetch", "-q", "origin")
        git(other, "checkout", "-q", "-b", BRANCH, f"origin/{BRANCH}")
        moved = self._commit(other, "theirs")
        git(other, "push", "-q", "origin", BRANCH)
        self._commit(pair.clone, "ours")

        with pytest.raises(SEGitHostRefusedError) as raised:
            asyncio.run(self._adapter().push_branch(BRANCH, lease))

        assert "moved" in raised.value.cause
        assert (raised.value.adapter_id, raised.value.operation) == ("gitlab", "push_branch")
        assert self._remote(pair) == moved

    def test_a_push_that_would_rewrite_the_remote_history_is_refused(self, pair: Pair) -> None:
        lease = self._remote(pair)
        git(pair.clone, "commit", "-q", "--amend", "-m", "rewritten")

        with pytest.raises(SEGitHostRefusedError) as raised:
            asyncio.run(self._adapter().push_branch(BRANCH, lease))

        assert "rewrite" in raised.value.cause
        assert self._remote(pair) == lease

    @pytest.mark.parametrize("branch", ["main", "develop"])
    def test_a_lease_push_to_a_long_lived_branch_is_reserved(self, branch: str, pair: Pair) -> None:
        lease = self._remote(pair)
        git(pair.clone, "branch", branch)

        with pytest.raises(SEGitHostReservedError):
            asyncio.run(self._adapter().push_branch(branch, lease))

        assert git(pair.origin, "for-each-ref", "--format=%(refname)") == f"refs/heads/{BRANCH}"
