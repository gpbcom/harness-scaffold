from __future__ import annotations

from typing import List, Optional

import pytest

from hscaffold.model.module.qa.enums import FindingKind, Impact, Severity
from hscaffold.model.module.qa.judge.answer.answer import TriageAnswer
from hscaffold.model.module.qa.judge.candidate.candidate import TriageCandidate
from hscaffold.model.module.qa.judge.enums import FindingSource, TriageStatus
from hscaffold.model.module.qa.judge.outcome.outcome import TriageOutcome
from hscaffold.module.qa.verdict.triage.tree.tree import TriageTree


class TestTriageTree:
    DELIVERED: List[str] = ["UC-A1-04", "R-A1-07"]

    @staticmethod
    def candidate(
        source: FindingSource = FindingSource.SCRIPT,
        reproduced: bool = True,
        intermittent: bool = False,
        spec_refs: Optional[List[str]] = None,
        severity: Optional[Severity] = None,
    ) -> TriageCandidate:
        return TriageCandidate(
            id="c-1",
            source=source,
            persona="accountant",
            scenario="s-1",
            spec_refs=["UC-A1-04"] if spec_refs is None else spec_refs,
            severity=severity,
            reproduced=reproduced,
            intermittent=intermittent,
            evidence=["out/run.log"],
        )

    @staticmethod
    def answer(
        kind: FindingKind,
        spec_refs: Optional[List[str]] = None,
        severity: Optional[Severity] = Severity.S3,
    ) -> TriageAnswer:
        refs = ["UC-A1-04"] if spec_refs is None else spec_refs
        if kind == FindingKind.BUG:
            return TriageAnswer(
                candidate="c-1", kind=kind, impact=Impact.HIGH, severity=severity, spec_refs=refs, quote="It saves."
            )
        return TriageAnswer(candidate="c-1", kind=kind, impact=Impact.MEDIUM, spec_refs=refs)

    @pytest.mark.parametrize(
        ("reproduced", "answer_kind", "refs", "expected"),
        [
            (False, FindingKind.BUG, ["UC-A1-04"], FindingKind.USABILITY_ISSUE),
            (False, FindingKind.AMBIGUITY, ["UC-A1-04"], FindingKind.USABILITY_ISSUE),
            (True, FindingKind.TEST_DEFECT, ["UC-A1-04"], FindingKind.TEST_DEFECT),
            (True, FindingKind.NOT_YET_DELIVERED, ["UC-A1-04"], FindingKind.NOT_YET_DELIVERED),
            (True, FindingKind.BUG, ["UC-Z9-01"], FindingKind.NOT_YET_DELIVERED),
            (True, FindingKind.AMBIGUITY, ["UC-Z9-01"], FindingKind.NOT_YET_DELIVERED),
            (True, FindingKind.AMBIGUITY, ["UC-A1-04"], FindingKind.AMBIGUITY),
            (True, FindingKind.USABILITY_ISSUE, ["UC-A1-04"], FindingKind.USABILITY_ISSUE),
            (True, FindingKind.BUG, ["UC-A1-04"], FindingKind.BUG),
            (True, FindingKind.BUG, ["UC-Z9-01", "R-A1-07"], FindingKind.BUG),
        ],
    )
    def test_labelled_sample_failures_get_their_kind(
        self, reproduced: bool, answer_kind: FindingKind, refs: List[str], expected: FindingKind
    ) -> None:
        candidate = self.candidate(source=FindingSource.AGENT, reproduced=reproduced, spec_refs=refs)
        outcome = TriageTree().apply(candidate, self.answer(answer_kind, spec_refs=refs), self.DELIVERED)
        assert outcome.kind == expected
        assert outcome.status == TriageStatus.CLASSIFIED

    def test_a_flaky_script_candidate_goes_to_test_defect_with_no_answer(self) -> None:
        outcome = TriageTree().before(self.candidate(reproduced=False))
        assert outcome == TriageOutcome(
            candidate="c-1",
            status=TriageStatus.CLASSIFIED,
            kind=FindingKind.TEST_DEFECT,
            persona="accountant",
            spec_refs=["UC-A1-04"],
        )

    def test_a_reproduced_candidate_is_left_to_the_agent(self) -> None:
        assert TriageTree().before(self.candidate()) is None

    def test_an_agent_finding_is_left_to_the_agent(self) -> None:
        assert TriageTree().before(self.candidate(source=FindingSource.AGENT, reproduced=False)) is None

    def test_an_agent_finding_without_a_script_answered_bug_becomes_a_usability_issue(self) -> None:
        candidate = self.candidate(source=FindingSource.AGENT, reproduced=False)
        outcome = TriageTree().apply(candidate, self.answer(FindingKind.BUG), self.DELIVERED)
        assert outcome.kind == FindingKind.USABILITY_ISSUE
        assert outcome.kind != FindingKind.BUG
        assert outcome.severity is None

    def test_a_bug_citing_only_undelivered_ids_becomes_not_yet_delivered(self) -> None:
        answer = self.answer(FindingKind.BUG, spec_refs=["UC-Z9-01", "UC-Z9-02"])
        outcome = TriageTree().apply(self.candidate(), answer, self.DELIVERED)
        assert outcome.kind == FindingKind.NOT_YET_DELIVERED
        assert outcome.severity is None

    def test_a_bug_from_a_scenario_takes_the_scenarios_severity_over_the_agents(self) -> None:
        candidate = self.candidate(severity=Severity.S1)
        outcome = TriageTree().apply(candidate, self.answer(FindingKind.BUG, severity=Severity.S4), self.DELIVERED)
        assert outcome.kind == FindingKind.BUG
        assert outcome.severity == Severity.S1

    def test_a_bug_without_a_scenario_severity_takes_the_agents(self) -> None:
        outcome = TriageTree().apply(
            self.candidate(), self.answer(FindingKind.BUG, severity=Severity.S2), self.DELIVERED
        )
        assert outcome.severity == Severity.S2

    def test_an_intermittent_candidate_gives_an_intermittent_bug(self) -> None:
        outcome = TriageTree().apply(self.candidate(intermittent=True), self.answer(FindingKind.BUG), self.DELIVERED)
        assert outcome.kind == FindingKind.BUG
        assert outcome.intermittent is True

    def test_a_bug_keeps_the_answers_impact_quote_and_references(self) -> None:
        outcome = TriageTree().apply(self.candidate(), self.answer(FindingKind.BUG), self.DELIVERED)
        assert outcome.candidate == "c-1"
        assert outcome.persona == "accountant"
        assert outcome.impact == Impact.HIGH
        assert outcome.quote == "It saves."
        assert outcome.spec_refs == ["UC-A1-04"]

    def test_an_intermittent_candidate_that_is_not_a_bug_is_not_intermittent(self) -> None:
        outcome = TriageTree().apply(
            self.candidate(intermittent=True), self.answer(FindingKind.AMBIGUITY), self.DELIVERED
        )
        assert outcome.kind == FindingKind.AMBIGUITY
        assert outcome.intermittent is False

    def test_a_bug_with_no_cited_id_stays_a_bug(self) -> None:
        candidate = self.candidate(spec_refs=[])
        answer = self.answer(FindingKind.BUG, spec_refs=["UC-A1-04"])
        assert TriageTree().apply(candidate, answer, self.DELIVERED).kind == FindingKind.BUG

    def test_failed_gives_an_unclassified_triage_failed_outcome(self) -> None:
        outcome = TriageTree().failed(self.candidate())
        assert outcome.status == TriageStatus.TRIAGE_FAILED
        assert outcome.kind is None
        assert outcome.candidate == "c-1"
        assert outcome.persona == "accountant"

    def test_the_same_inputs_give_equal_outcomes_twice(self) -> None:
        tree = TriageTree()
        candidate = self.candidate(intermittent=True, severity=Severity.S2)
        answer = self.answer(FindingKind.BUG)
        assert tree.apply(candidate, answer, self.DELIVERED) == tree.apply(candidate, answer, self.DELIVERED)
