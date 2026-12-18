from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.board.branch.verdict.verdict import BranchVerdict
from hscaffold.module.board.branch.rebase.rebase import BranchRebase
from hscaffold.module.board.branch.repository.repository import BranchRepository


class TestConflict:
    def _conflicting(self, repository: Path, git: Callable[..., str], commit: Callable[..., str]) -> str:
        git(repository, "checkout", "-q", "-b", "feature/clash", "main")
        own = commit(repository, "shared.txt", "from the branch\n")
        git(repository, "checkout", "-q", "develop")
        commit(repository, "shared.txt", "from the base\n")
        git(repository, "checkout", "-q", "-b", "feature/fine", "main")
        git(repository, "checkout", "-q", "main")
        return own

    def test_a_conflict_leaves_the_branch_and_the_next_one_is_still_rebased(
        self,
        repository: Path,
        git: Callable[..., str],
        commit: Callable[..., str],
        verdict: Callable[..., BranchVerdict],
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        own = self._conflicting(repository, git, commit)
        git(repository, "checkout", "-q", "feature/fine")
        fine = commit(repository, "fine.txt", "fine\n")
        git(repository, "checkout", "-q", "main")
        subject = BranchRebase(BranchRepository(repository), TerminalConsole())
        verdicts = [verdict("feature/clash"), verdict("feature/fine")]
        assert asyncio.run(subject.rebase(verdicts, "develop", "develop")) is False
        assert git(repository, "rev-parse", "feature/clash") == own
        git(repository, "merge-base", "--is-ancestor", "develop", "feature/fine")
        assert git(repository, "rev-parse", "feature/fine") != fine
        out = capsys.readouterr().out
        assert "Left feature/clash as it is: it does not rebase onto develop without a conflict." in out
        assert "Rebased feature/fine onto develop." in out

    def test_no_rebase_stays_in_progress_and_no_temporary_worktree_is_left(
        self,
        repository: Path,
        git: Callable[..., str],
        commit: Callable[..., str],
        verdict: Callable[..., BranchVerdict],
    ) -> None:
        self._conflicting(repository, git, commit)
        before = git(repository, "worktree", "list", "--porcelain")
        subject = BranchRebase(BranchRepository(repository), TerminalConsole())
        asyncio.run(subject.rebase([verdict("feature/clash")], "develop", "develop"))
        assert git(repository, "worktree", "list", "--porcelain") == before
        assert not (repository / ".git" / "rebase-merge").exists()
        assert not (repository / ".git" / "rebase-apply").exists()
        assert git(repository, "status", "--porcelain") == ""
        assert git(repository, "branch", "--show-current") == "main"
