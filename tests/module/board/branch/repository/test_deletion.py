from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Callable, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.git.exception import SEGitError
from hscaffold.model.module.board.branch.reference.reference import BranchReference
from hscaffold.module.board.branch.repository.repository import BranchRepository


class TestBranchRepositoryDeletion:
    def _names(self, references: List[BranchReference]) -> List[str]:
        return [reference.name for reference in references]

    def test_a_local_branch_is_deleted(self, repository: Path) -> None:
        repo = BranchRepository(repository)
        asyncio.run(repo.delete_local("develop"))
        assert "develop" not in self._names(asyncio.run(repo.heads()))

    def test_deleting_an_unknown_local_branch_is_refused(self, repository: Path) -> None:
        with pytest.raises(SEGitError):
            asyncio.run(BranchRepository(repository).delete_local("no-such-branch"))

    def test_a_tracking_reference_is_deleted(self, repository: Path, remote: Path) -> None:
        repo = BranchRepository(repository)
        asyncio.run(repo.delete_tracked("origin", "develop"))
        assert "develop" not in self._names(asyncio.run(repo.tracked("origin")))
        assert "main" in self._names(asyncio.run(repo.tracked("origin")))

    def test_a_tracking_reference_already_gone_is_left_alone(self, repository: Path, remote: Path) -> None:
        repo = BranchRepository(repository)
        asyncio.run(repo.delete_tracked("origin", "develop"))
        asyncio.run(repo.delete_tracked("origin", "develop"))
        assert "develop" not in self._names(asyncio.run(repo.tracked("origin")))

    def test_a_worktree_with_uncommitted_files_is_removed(self, repository: Path, git: Callable[..., str]) -> None:
        path = repository.parent / "linked tree é"
        git(repository, "worktree", "add", "-q", "-b", "feature", str(path))
        (path / "README.md").write_text("changed\n", encoding="utf-8")
        (path / "untracked.txt").write_text("new\n", encoding="utf-8")
        repo = BranchRepository(repository)
        asyncio.run(repo.remove_worktree(path))
        assert not path.exists()
        assert asyncio.run(repo.worktrees()) == []
