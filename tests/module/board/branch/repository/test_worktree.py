from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Callable

# First-party imports
from hscaffold.model.module.board.branch.worktree.worktree import BranchWorktree
from hscaffold.module.board.branch.repository.repository import BranchRepository


class TestBranchRepositoryWorktree:
    def _linked(self, repository: Path, git: Callable[..., str], *arguments: str) -> Path:
        path = repository.parent / "linked tree é"
        git(repository, "worktree", "add", "-q", *arguments, str(path))
        return path

    def test_a_linked_worktree_is_listed(self, repository: Path, git: Callable[..., str]) -> None:
        path = self._linked(repository, git, "-b", "feature")
        worktrees = asyncio.run(BranchRepository(repository).worktrees())
        assert worktrees == [BranchWorktree(branch="feature", path=path.resolve())]

    def test_the_main_checkout_branch_is_in_use_and_not_listed(self, repository: Path, git: Callable[..., str]) -> None:
        self._linked(repository, git, "-b", "feature")
        repo = BranchRepository(repository)
        assert "main" in asyncio.run(repo.in_use())
        assert "main" not in [worktree.branch for worktree in asyncio.run(repo.worktrees())]

    def test_the_branch_of_the_worktree_given_as_root_is_in_use_and_not_listed(
        self, repository: Path, git: Callable[..., str]
    ) -> None:
        path = self._linked(repository, git, "-b", "feature")
        repo = BranchRepository(path)
        assert asyncio.run(repo.in_use()) == {"main", "feature"}
        assert asyncio.run(repo.worktrees()) == []

    def test_a_locked_worktree_branch_is_in_use_and_not_listed(self, repository: Path, git: Callable[..., str]) -> None:
        path = self._linked(repository, git, "-b", "feature")
        git(repository, "worktree", "lock", str(path))
        repo = BranchRepository(repository)
        assert "feature" in asyncio.run(repo.in_use())
        assert asyncio.run(repo.worktrees()) == []

    def test_a_detached_worktree_is_in_neither(self, repository: Path, git: Callable[..., str]) -> None:
        self._linked(repository, git, "--detach")
        repo = BranchRepository(repository)
        assert asyncio.run(repo.in_use()) == {"main"}
        assert asyncio.run(repo.worktrees()) == []

    def test_the_common_folder_of_a_linked_worktree_is_the_main_git_folder(
        self, repository: Path, git: Callable[..., str]
    ) -> None:
        path = self._linked(repository, git, "-b", "feature")
        assert asyncio.run(BranchRepository(path).common_folder()) == (repository / ".git").resolve()
