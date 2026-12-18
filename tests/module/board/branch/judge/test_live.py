from __future__ import annotations

# Standard library imports
import asyncio
from typing import Callable, List, Optional, Set

# First-party imports
from hscaffold.model.module.board.branch.enums import (
    BranchAction,
    BranchLocation,
    BranchReason,
    BranchVerdictKind,
)
from hscaffold.model.module.board.branch.verdict.verdict import BranchVerdict
from hscaffold.module.board.branch.judge.judge import BranchJudge


class TestLive:
    def _judge(
        self, judge: BranchJudge, name: str, references: List[str], done: Optional[Set[str]] = None
    ) -> BranchVerdict:
        return asyncio.run(judge.judge(name, references, BranchLocation.BOTH, done or set(), set()))

    def test_own_commits_make_a_live_branch_to_rebase(
        self, judge: BranchJudge, git: Callable[..., str], commit: Callable[[str, str], str]
    ) -> None:
        git("switch", "-q", "-c", "feature/billing")
        commit("billing.txt", "Add billing")
        verdict = self._judge(judge, "feature/billing", ["feature/billing"])
        assert verdict.verdict == BranchVerdictKind.LIVE
        assert verdict.reason == BranchReason.OWN_COMMITS
        assert verdict.action == BranchAction.REBASE
        assert verdict.ticket is None

    def test_a_commit_of_a_ticket_not_done_keeps_the_branch_live(
        self, judge: BranchJudge, git: Callable[..., str], commit: Callable[[str, str], str]
    ) -> None:
        git("switch", "-q", "-c", "feature/T1.01")
        commit("a.txt", "T1.01: first attempt")
        commit("b.txt", "Work with no ticket")
        verdict = self._judge(judge, "feature/T1.01", ["feature/T1.01"], {"T1.01"})
        assert verdict.verdict == BranchVerdictKind.LIVE
        assert verdict.action == BranchAction.REBASE

    def test_a_commit_of_another_ticket_not_done_keeps_the_branch_live(
        self, judge: BranchJudge, git: Callable[..., str], commit: Callable[[str, str], str]
    ) -> None:
        git("switch", "-q", "-c", "feature/T1.01")
        commit("a.txt", "T1.01: first attempt")
        commit("b.txt", "T9.09: someone else's work")
        verdict = self._judge(judge, "feature/T1.01", ["feature/T1.01"], {"T1.01"})
        assert verdict.verdict == BranchVerdictKind.LIVE

    def test_a_branch_without_a_ticket_is_never_superseded(
        self, judge: BranchJudge, git: Callable[..., str], commit: Callable[[str, str], str]
    ) -> None:
        git("switch", "-q", "-c", "feature/billing")
        commit("a.txt", "T1.01: finished work")
        verdict = self._judge(judge, "feature/billing", ["feature/billing"], {"T1.01"})
        assert verdict.verdict == BranchVerdictKind.LIVE

    def test_an_orphan_branch_is_not_comparable_and_left_alone(
        self, judge: BranchJudge, git: Callable[..., str], commit: Callable[[str, str], str]
    ) -> None:
        git("switch", "-q", "--orphan", "feature/orphan")
        commit("orphan.txt", "Unrelated history")
        verdict = self._judge(judge, "feature/orphan", ["feature/orphan"])
        assert verdict.verdict == BranchVerdictKind.LIVE
        assert verdict.reason == BranchReason.NOT_COMPARABLE
        assert verdict.action == BranchAction.NONE

    def test_a_hash_that_is_not_here_is_not_comparable(self, judge: BranchJudge) -> None:
        verdict = self._judge(judge, "feature/gone", ["0" * 40])
        assert verdict.verdict == BranchVerdictKind.LIVE
        assert verdict.reason == BranchReason.NOT_COMPARABLE
        assert verdict.action == BranchAction.NONE

    def test_merged_locally_with_own_commits_on_the_host_gives_live(
        self, judge: BranchJudge, git: Callable[..., str], commit: Callable[[str, str], str]
    ) -> None:
        git("branch", "feature/billing")
        git("switch", "-q", "-c", "remote-copy", "develop")
        remote = commit("billing.txt", "Add billing")
        verdict = self._judge(judge, "feature/billing", ["feature/billing", remote])
        assert verdict.verdict == BranchVerdictKind.LIVE
        assert verdict.reason == BranchReason.OWN_COMMITS
        assert verdict.action == BranchAction.REBASE
