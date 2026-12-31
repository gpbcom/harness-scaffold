from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path

# First-party imports
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.module.board.babysit.clean.clean import RoundWorktrees
from tests.core.git.sample_repository import SampleRepository
from tests.module.ticket.run.helpers import TICKET, git, worktrees


class TestRoundWorktrees:
    OTHER_TICKET = "T1.02"

    def _repository(self, tmp_path: Path) -> Path:
        return SampleRepository().create(tmp_path / "checkout")

    def _worktree(self, root: Path, ticket_id: str, task: str) -> Path:
        return asyncio.run(WorktreeFolder(root, ticket_id).create(task)).path

    def test_the_worktrees_of_the_ticket_are_removed_and_returned(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        before = worktrees(root)
        paths = [self._worktree(root, TICKET, task) for task in ("K01", "K02")]
        removed = asyncio.run(RoundWorktrees(root).remove(TICKET))
        assert sorted(removed) == sorted(paths)
        assert not [path for path in paths if path.exists()]
        assert worktrees(root) == before

    def test_a_second_removal_removes_nothing(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        self._worktree(root, TICKET, "K01")
        cleaner = RoundWorktrees(root)
        asyncio.run(cleaner.remove(TICKET))
        assert asyncio.run(cleaner.remove(TICKET)) == []

    def test_the_worktrees_of_another_ticket_and_the_checkout_stay(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        head = git(root, "rev-parse", "HEAD")
        mine = self._worktree(root, TICKET, "K01")
        other = self._worktree(root, self.OTHER_TICKET, "K01")
        assert asyncio.run(RoundWorktrees(root).remove(TICKET)) == [mine]
        assert other.is_dir()
        assert len(worktrees(root)) == 2
        assert git(root, "rev-parse", "HEAD") == head
        assert (root / "README.md").is_file()
