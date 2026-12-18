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


class TestDeletion:
    def _judge(
        self, judge: BranchJudge, name: str, references: List[str], done: Optional[Set[str]] = None
    ) -> BranchVerdict:
        return asyncio.run(judge.judge(name, references, BranchLocation.BOTH, done or set(), set()))

    def test_an_ancestor_of_the_base_is_merged_and_deleted(self, judge: BranchJudge, git: Callable[..., str]) -> None:
        git("branch", "feature/old")
        verdict = self._judge(judge, "feature/old", ["feature/old"])
        assert verdict.verdict == BranchVerdictKind.MERGED
        assert verdict.reason == BranchReason.ANCESTOR
        assert verdict.action == BranchAction.DELETE

    def test_a_cherry_picked_commit_is_merged_as_integrated(
        self, judge: BranchJudge, git: Callable[..., str], commit: Callable[[str, str], str]
    ) -> None:
        git("switch", "-q", "-c", "feature/picked")
        picked = commit("picked.txt", "Add the picked file")
        git("switch", "-q", "develop")
        commit("other.txt", "Another change on the base")
        git("cherry-pick", picked)
        verdict = self._judge(judge, "feature/picked", ["feature/picked"])
        assert verdict.verdict == BranchVerdictKind.MERGED
        assert verdict.reason == BranchReason.INTEGRATED
        assert verdict.action == BranchAction.DELETE

    def test_own_commits_of_done_tickets_are_abandoned_and_deleted(
        self, judge: BranchJudge, git: Callable[..., str], commit: Callable[[str, str], str]
    ) -> None:
        git("switch", "-q", "-c", "feature/T1.01")
        commit("a.txt", "T1.01: first attempt")
        commit("b.txt", "T1.01 second attempt")
        verdict = self._judge(judge, "feature/T1.01", ["feature/T1.01"], {"T1.01"})
        assert verdict.verdict == BranchVerdictKind.ABANDONED
        assert verdict.reason == BranchReason.SUPERSEDED
        assert verdict.action == BranchAction.DELETE
        assert verdict.ticket == "T1.01"

    def test_merged_locally_and_abandoned_on_the_host_gives_abandoned(
        self, judge: BranchJudge, git: Callable[..., str], commit: Callable[[str, str], str]
    ) -> None:
        git("branch", "feature/T1.01")
        git("switch", "-q", "-c", "remote-copy", "develop")
        remote = commit("a.txt", "T1.01: first attempt")
        verdict = self._judge(judge, "feature/T1.01", ["feature/T1.01", remote], {"T1.01"})
        assert verdict.verdict == BranchVerdictKind.ABANDONED
        assert verdict.action == BranchAction.DELETE
