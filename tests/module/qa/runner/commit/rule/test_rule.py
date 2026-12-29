from __future__ import annotations

from typing import List, Optional

import pytest

from hscaffold.model.module.qa.commit.enums import CommitVerdictReason
from hscaffold.model.module.qa.commit.verdict.verdict import CommitVerdict
from hscaffold.model.module.qa.enums import PersonaVerdict, ReleaseStatus
from hscaffold.model.module.qa.verdict.verdict import RunVerdict
from hscaffold.module.qa.runner.commit.rule.rule import CommitVerdictRule

COMMIT: str = "0123456789abcdef0123456789abcdef01234567"
RUN_KEY: str = "abcdef012345"
RUN_ID: str = f"1.2.0-{RUN_KEY}-a1"
KNOWN: str = "bug-0000000000000001"
OTHER: str = "ux-0000000000000002"
PLANTED: str = "bug-ffffffffffffffff"


def a_verdict(status: ReleaseStatus, degraded: bool = False) -> RunVerdict:
    persona = PersonaVerdict.USABLE
    if status is ReleaseStatus.BLOCKED:
        persona = PersonaVerdict.NOT_USABLE
    elif status is ReleaseStatus.PASS_WITH_FINDINGS and not degraded:
        persona = PersonaVerdict.USABLE_WITH_WORKAROUNDS
    return RunVerdict.model_validate(
        {
            "run_id": RUN_ID,
            "run_key": RUN_KEY,
            "persona_verdicts": {"buyer": persona},
            "release_status": status,
            "counts": {},
            "script_results": [],
            "degraded": degraded,
            "coverage": {"covered": 0, "delivered": 0},
        }
    )


def judged(verdict: Optional[RunVerdict], fingerprints: List[str], baseline: Optional[List[str]]) -> CommitVerdict:
    return CommitVerdictRule().judge(COMMIT, verdict, fingerprints, baseline, "build-7")


class TestCommitVerdictRule:
    def test_a_passing_run_passes_the_commit(self) -> None:
        result = judged(a_verdict(ReleaseStatus.PASS), [], [])

        assert result.passed is True
        assert result.reason is CommitVerdictReason.PASS
        assert result.new_fingerprints == []

    def test_a_judged_commit_carries_the_commit_the_build_the_run_and_its_status(self) -> None:
        result = judged(a_verdict(ReleaseStatus.PASS), [], [])

        assert result.commit == COMMIT
        assert result.build == "build-7"
        assert result.run_id == RUN_ID
        assert result.release_status is ReleaseStatus.PASS

    def test_the_build_is_left_out_when_none_is_given(self) -> None:
        result = CommitVerdictRule().judge(COMMIT, a_verdict(ReleaseStatus.PASS), [], [])

        assert result.build is None

    def test_findings_the_baseline_already_had_pass_as_known_findings(self) -> None:
        result = judged(a_verdict(ReleaseStatus.PASS_WITH_FINDINGS), [KNOWN], [KNOWN, OTHER])

        assert result.passed is True
        assert result.reason is CommitVerdictReason.KNOWN_FINDINGS
        assert result.release_status is ReleaseStatus.PASS_WITH_FINDINGS
        assert result.new_fingerprints == []

    def test_a_planted_fingerprint_the_baseline_lacks_fails_and_is_listed(self) -> None:
        result = judged(a_verdict(ReleaseStatus.PASS_WITH_FINDINGS), [KNOWN, PLANTED], [KNOWN])

        assert result.passed is False
        assert result.reason is CommitVerdictReason.NEW_FINDING
        assert result.new_fingerprints == [PLANTED]

    def test_the_new_fingerprints_are_sorted_and_listed_once(self) -> None:
        result = judged(a_verdict(ReleaseStatus.PASS_WITH_FINDINGS), [OTHER, PLANTED, OTHER], [])

        assert result.new_fingerprints == [PLANTED, OTHER]

    def test_without_a_run_on_the_head_before_the_fix_every_finding_is_new(self) -> None:
        result = judged(a_verdict(ReleaseStatus.PASS_WITH_FINDINGS), [OTHER, KNOWN], None)

        assert result.passed is False
        assert result.reason is CommitVerdictReason.NEW_FINDING
        assert result.new_fingerprints == [KNOWN, OTHER]

    @pytest.mark.parametrize(
        ("status", "reason"),
        [
            (ReleaseStatus.BLOCKED, CommitVerdictReason.BLOCKED),
            (ReleaseStatus.ABORTED, CommitVerdictReason.ABORTED),
        ],
    )
    def test_a_blocked_or_aborted_run_fails_even_with_only_known_findings(
        self, status: ReleaseStatus, reason: CommitVerdictReason
    ) -> None:
        result = judged(a_verdict(status), [KNOWN], [KNOWN])

        assert result.passed is False
        assert result.reason is reason
        assert result.release_status is status
        assert result.run_id == RUN_ID

    def test_a_run_without_a_verdict_is_aborted(self) -> None:
        result = judged(None, [], [])

        assert result.passed is False
        assert result.reason is CommitVerdictReason.ABORTED
        assert result.commit == COMMIT
        assert result.build == "build-7"
        assert result.run_id is None
        assert result.release_status is None

    def test_a_degraded_run_with_findings_fails_as_degraded(self) -> None:
        result = judged(a_verdict(ReleaseStatus.PASS_WITH_FINDINGS, degraded=True), [KNOWN], [KNOWN])

        assert result.passed is False
        assert result.reason is CommitVerdictReason.DEGRADED

    def test_a_commit_of_a_fleet_not_set_up_has_no_passing_verdict(self) -> None:
        result = CommitVerdictRule().not_set_up(COMMIT)

        assert result.commit == COMMIT
        assert result.passed is False
        assert result.reason is CommitVerdictReason.NOT_SET_UP
        assert result.release_status is None
        assert result.run_id is None

    def test_the_same_inputs_judged_twice_give_equal_verdicts(self) -> None:
        verdict = a_verdict(ReleaseStatus.PASS_WITH_FINDINGS)

        first = judged(verdict, [PLANTED, KNOWN], [KNOWN])
        second = judged(verdict, [PLANTED, KNOWN], [KNOWN])

        assert first == second
