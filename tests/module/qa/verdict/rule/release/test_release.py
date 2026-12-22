from __future__ import annotations

from typing import Dict, List

import pytest

from hscaffold.model.module.qa.enums import FindingKind, PersonaVerdict, ReleaseStatus, Severity
from hscaffold.model.module.qa.judge.enums import TriageStatus
from hscaffold.model.module.qa.judge.outcome.outcome import TriageOutcome
from hscaffold.module.qa.verdict.rule.release.release import ReleaseStatusRule


def a_bug(severity: Severity) -> TriageOutcome:
    return TriageOutcome(
        candidate="candidate-1",
        status=TriageStatus.CLASSIFIED,
        kind=FindingKind.BUG,
        persona="buyer",
        severity=severity,
        spec_refs=["UC-F8-02"],
        quote="A quotation of the specification.",
        intermittent=False,
    )


USABLE: Dict[str, PersonaVerdict] = {"buyer": PersonaVerdict.USABLE, "seller": PersonaVerdict.NOT_APPLICABLE}


class TestReleaseStatusRule:
    @pytest.mark.parametrize("degraded", [False, True])
    def test_an_aborted_run_is_aborted_whatever_else_it_holds(self, degraded: bool) -> None:
        outcomes: List[TriageOutcome] = [a_bug(Severity.S1)]
        status = ReleaseStatusRule().status({"buyer": PersonaVerdict.NOT_USABLE}, outcomes, degraded, True)
        assert status is ReleaseStatus.ABORTED

    def test_an_open_s1_bug_blocks_the_release(self) -> None:
        assert ReleaseStatusRule().status(USABLE, [a_bug(Severity.S1)], False, False) is ReleaseStatus.BLOCKED

    def test_a_not_usable_persona_blocks_the_release(self) -> None:
        verdicts = {"buyer": PersonaVerdict.USABLE, "seller": PersonaVerdict.NOT_USABLE}
        assert ReleaseStatusRule().status(verdicts, [], False, False) is ReleaseStatus.BLOCKED

    def test_an_s2_bug_alone_does_not_block_the_release(self) -> None:
        assert ReleaseStatusRule().status(USABLE, [a_bug(Severity.S2)], False, False) is ReleaseStatus.PASS

    def test_a_persona_usable_with_workarounds_gives_pass_with_findings(self) -> None:
        verdicts = {"buyer": PersonaVerdict.USABLE_WITH_WORKAROUNDS}
        assert ReleaseStatusRule().status(verdicts, [], False, False) is ReleaseStatus.PASS_WITH_FINDINGS

    def test_a_degraded_run_that_would_pass_is_pass_with_findings_never_pass(self) -> None:
        assert ReleaseStatusRule().status(USABLE, [], True, False) is ReleaseStatus.PASS_WITH_FINDINGS

    def test_a_degraded_run_with_an_s1_bug_is_still_blocked(self) -> None:
        assert ReleaseStatusRule().status(USABLE, [a_bug(Severity.S1)], True, False) is ReleaseStatus.BLOCKED

    def test_every_applicable_persona_usable_and_no_s1_bug_passes(self) -> None:
        assert ReleaseStatusRule().status(USABLE, [], False, False) is ReleaseStatus.PASS

    def test_no_persona_at_all_passes(self) -> None:
        assert ReleaseStatusRule().status({}, [], False, False) is ReleaseStatus.PASS
