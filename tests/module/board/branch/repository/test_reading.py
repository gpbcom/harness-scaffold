from __future__ import annotations

# Standard library imports
import asyncio
import shutil
from pathlib import Path
from typing import Callable, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.board.branch.reference.reference import BranchReference
from hscaffold.module.board.branch.exception import SEBranchRepositoryMissing
from hscaffold.module.board.branch.repository.repository import BranchRepository


class TestBranchRepositoryReading:
    def _expected(self, git: Callable[..., str], repository: Path) -> List[BranchReference]:
        return [BranchReference(name=name, commit=git(repository, "rev-parse", name)) for name in ("develop", "main")]

    def test_a_repository_passes_the_check(self, repository: Path) -> None:
        asyncio.run(BranchRepository(repository).check())

    def test_a_folder_that_is_no_repository_fails_the_check(self, tmp_path: Path) -> None:
        folder = tmp_path / "plain folder"
        folder.mkdir()
        with pytest.raises(SEBranchRepositoryMissing):
            asyncio.run(BranchRepository(folder).check())

    def test_no_remote_gives_none(self, repository: Path) -> None:
        assert asyncio.run(BranchRepository(repository).remote()) is None

    def test_origin_is_the_remote(self, repository: Path, remote: Path) -> None:
        assert asyncio.run(BranchRepository(repository).remote()) == "origin"

    def test_origin_wins_over_other_remotes(self, repository: Path, remote: Path, git: Callable[..., str]) -> None:
        git(repository, "remote", "add", "alpha", str(remote))
        assert asyncio.run(BranchRepository(repository).remote()) == "origin"

    def test_the_first_name_sorted_is_the_remote_without_origin(
        self, repository: Path, remote: Path, git: Callable[..., str]
    ) -> None:
        git(repository, "remote", "rename", "origin", "zeta")
        git(repository, "remote", "add", "alpha", str(remote))
        assert asyncio.run(BranchRepository(repository).remote()) == "alpha"

    def test_heads_gives_each_local_branch_with_its_commit(self, repository: Path, git: Callable[..., str]) -> None:
        assert asyncio.run(BranchRepository(repository).heads()) == self._expected(git, repository)

    def test_tracked_leaves_out_the_remote_head(self, repository: Path, remote: Path, git: Callable[..., str]) -> None:
        git(repository, "remote", "set-head", "origin", "main")
        tracked = asyncio.run(BranchRepository(repository).tracked("origin"))
        assert tracked == self._expected(git, repository)

    def test_a_clone_tracks_its_branch_without_the_remote_head(
        self, shallow_clone: Path, git: Callable[..., str]
    ) -> None:
        assert git(shallow_clone, "rev-parse", "--is-shallow-repository") == "true"
        tracked = asyncio.run(BranchRepository(shallow_clone).tracked("origin"))
        assert [reference.name for reference in tracked] == ["main"]

    def test_the_shallow_repository_is_known(self, shallow_clone: Path, repository: Path) -> None:
        assert asyncio.run(BranchRepository(shallow_clone).shallow()) is True
        assert asyncio.run(BranchRepository(repository).shallow()) is False

    def test_fetch_brings_a_branch_pushed_by_another_clone(
        self, repository: Path, remote: Path, other_clone: Path, git: Callable[..., str]
    ) -> None:
        git(other_clone, "checkout", "-q", "-b", "feature/pushed")
        git(other_clone, "commit", "-q", "--allow-empty", "-m", "Pushed work")
        git(other_clone, "push", "-q", "origin", "feature/pushed")
        repo = BranchRepository(repository)
        assert asyncio.run(repo.fetch("origin")) is True
        assert "feature/pushed" in [reference.name for reference in asyncio.run(repo.tracked("origin"))]

    def test_fetch_brings_a_branch_in_a_single_branch_shallow_clone(
        self, shallow_clone: Path, other_clone: Path, git: Callable[..., str]
    ) -> None:
        git(other_clone, "checkout", "-q", "-b", "feature/pushed")
        git(other_clone, "commit", "-q", "--allow-empty", "-m", "Pushed work")
        git(other_clone, "push", "-q", "origin", "feature/pushed")
        repo = BranchRepository(shallow_clone)
        assert asyncio.run(repo.fetch("origin")) is True
        assert "feature/pushed" in [reference.name for reference in asyncio.run(repo.tracked("origin"))]

    def test_fetch_is_false_when_the_remote_folder_is_gone(self, repository: Path, remote: Path) -> None:
        shutil.rmtree(remote)
        assert asyncio.run(BranchRepository(repository).fetch("origin")) is False

    def test_fetch_moves_no_local_branch(
        self, repository: Path, remote: Path, other_clone: Path, git: Callable[..., str]
    ) -> None:
        git(other_clone, "commit", "-q", "--allow-empty", "-m", "Ahead on main")
        git(other_clone, "push", "-q", "origin", "main")
        repo = BranchRepository(repository)
        before = asyncio.run(repo.heads())
        assert asyncio.run(repo.fetch("origin")) is True
        assert asyncio.run(repo.heads()) == before
        tracked = {reference.name: reference.commit for reference in asyncio.run(repo.tracked("origin"))}
        assert tracked["main"] != {reference.name: reference.commit for reference in before}["main"]
