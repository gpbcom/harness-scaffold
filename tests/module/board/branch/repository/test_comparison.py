from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Callable

# First-party imports
from hscaffold.module.board.branch.repository.repository import BranchRepository


class TestBranchRepositoryComparison:
    def _commit(self, git: Callable[..., str], folder: Path, name: str, subject: str) -> None:
        (folder / name).write_text(subject, encoding="utf-8")
        git(folder, "add", name)
        git(folder, "commit", "-q", "-m", subject)

    def test_two_branches_of_one_history_are_compared(self, repository: Path) -> None:
        assert asyncio.run(BranchRepository(repository).compared("main", "develop")) is True

    def test_an_orphan_branch_is_not_compared(self, repository: Path, git: Callable[..., str]) -> None:
        git(repository, "checkout", "-q", "--orphan", "lone")
        git(repository, "commit", "-q", "-m", "Lone root")
        git(repository, "checkout", "-q", "main")
        assert asyncio.run(BranchRepository(repository).compared("main", "lone")) is False

    def test_an_unknown_commit_is_not_compared(self, repository: Path) -> None:
        assert asyncio.run(BranchRepository(repository).compared("main", "deadbeef" * 5)) is False

    def test_a_known_reference_resolves_and_an_unknown_one_does_not(self, repository: Path) -> None:
        repo = BranchRepository(repository)
        assert asyncio.run(repo.resolves("develop")) is True
        assert asyncio.run(repo.resolves("deadbeef" * 5)) is False

    def test_a_branch_behind_its_base_is_an_ancestor(self, repository: Path, git: Callable[..., str]) -> None:
        self._commit(git, repository, "a.txt", "Ahead on main")
        repo = BranchRepository(repository)
        assert asyncio.run(repo.ancestor("develop", "main")) is True
        assert asyncio.run(repo.ancestor("main", "develop")) is False

    def test_a_cherry_picked_commit_has_no_own_subject(self, repository: Path, git: Callable[..., str]) -> None:
        git(repository, "checkout", "-q", "-b", "feature")
        self._commit(git, repository, "a.txt", "Add a")
        git(repository, "checkout", "-q", "main")
        self._commit(git, repository, "b.txt", "Change b")
        git(repository, "cherry-pick", "feature")
        assert asyncio.run(BranchRepository(repository).own_subjects("main", "feature")) == []

    def test_commits_with_a_change_of_their_own_give_their_subjects(
        self, repository: Path, git: Callable[..., str]
    ) -> None:
        git(repository, "checkout", "-q", "-b", "feature")
        self._commit(git, repository, "a.txt", "First change")
        self._commit(git, repository, "b.txt", "Second change")
        subjects = asyncio.run(BranchRepository(repository).own_subjects("main", "feature"))
        assert sorted(subjects) == ["First change", "Second change"]

    def test_the_merge_commit_of_the_branch_gives_its_subject(self, repository: Path, git: Callable[..., str]) -> None:
        git(repository, "checkout", "-q", "-b", "feature")
        self._commit(git, repository, "a.txt", "Feature change")
        git(repository, "checkout", "-q", "develop")
        self._commit(git, repository, "d.txt", "Develop change")
        git(repository, "checkout", "-q", "feature")
        git(repository, "merge", "-q", "--no-ff", "-m", "Merge develop into feature", "develop")
        subjects = asyncio.run(BranchRepository(repository).own_subjects("main", "feature"))
        assert "Merge develop into feature" in subjects
        assert "Feature change" in subjects
