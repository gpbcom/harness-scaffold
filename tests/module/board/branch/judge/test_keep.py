from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Callable, Optional, Set

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.board.branch.enums import (
    BranchAction,
    BranchLocation,
    BranchReason,
    BranchVerdictKind,
)
from hscaffold.model.module.board.branch.verdict.verdict import BranchVerdict
from hscaffold.module.board.branch.judge.judge import BranchJudge


class TestKeep:
    def _judge(
        self,
        judge: BranchJudge,
        name: str,
        done: Optional[Set[str]] = None,
        in_use: Optional[Set[str]] = None,
    ) -> BranchVerdict:
        return asyncio.run(judge.judge(name, [name], BranchLocation.LOCAL, done or set(), in_use or set()))

    @pytest.mark.parametrize("name", ["main", "develop", "Develop"])
    def test_a_protected_branch_is_kept_whatever_its_case(
        self, judge: BranchJudge, git: Callable[..., str], name: str
    ) -> None:
        git("update-ref", f"refs/heads/{name}", "develop")
        verdict = self._judge(judge, name)
        assert verdict.verdict == BranchVerdictKind.KEEP
        assert verdict.reason == BranchReason.PROTECTED
        assert verdict.action == BranchAction.NONE

    def test_a_branch_in_use_is_kept_open(
        self, judge: BranchJudge, git: Callable[..., str], commit: Callable[[str, str], str]
    ) -> None:
        git("switch", "-q", "-c", "feature/work")
        commit("work.txt", "Work")
        verdict = self._judge(judge, "feature/work", in_use={"feature/work"})
        assert verdict.verdict == BranchVerdictKind.KEEP
        assert verdict.reason == BranchReason.OPEN
        assert verdict.action == BranchAction.NONE

    def test_a_ticket_that_is_not_done_keeps_its_branch_even_when_an_ancestor_of_the_base(
        self, judge: BranchJudge, git: Callable[..., str]
    ) -> None:
        git("branch", "feature/T6.05")
        verdict = self._judge(judge, "feature/T6.05", done={"T1.01"})
        assert verdict.verdict == BranchVerdictKind.KEEP
        assert verdict.reason == BranchReason.OPEN
        assert verdict.ticket == "T6.05"
        assert verdict.action == BranchAction.NONE

    def test_a_done_ticket_does_not_keep_its_branch(self, judge: BranchJudge, git: Callable[..., str]) -> None:
        git("branch", "feature/T6.05")
        verdict = self._judge(judge, "feature/T6.05", done={"T6.05"})
        assert verdict.verdict == BranchVerdictKind.MERGED

    def test_the_worktree_is_in_the_verdict(self, judge: BranchJudge, git: Callable[..., str], tmp_path: Path) -> None:
        git("branch", "feature/T6.05")
        worktree = tmp_path / "tickets" / "T6.05"
        verdict = asyncio.run(
            judge.judge("feature/T6.05", ["feature/T6.05"], BranchLocation.BOTH, set(), set(), worktree)
        )
        assert verdict.worktree == worktree
        assert verdict.location == BranchLocation.BOTH
        assert verdict.base == "develop"
