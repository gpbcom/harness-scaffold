from __future__ import annotations

from typing import Dict, List, Optional

from hscaffold.model.module.qa.enums import FindingKind, Impact, PersonaVerdict, ReleaseStatus, Severity
from hscaffold.model.module.qa.judge.enums import TriageStatus
from hscaffold.model.module.qa.judge.outcome.outcome import TriageOutcome
from hscaffold.model.module.qa.release.manifest.manifest import ReleaseManifest
from hscaffold.model.module.qa.scenario.enums import ScenarioStatus
from hscaffold.model.module.qa.scenario.scenario import QaScenario
from hscaffold.model.module.qa.verdict.count.count import FindingCount
from hscaffold.model.module.qa.verdict.count.kind.kind import FindingCounts
from hscaffold.model.module.qa.verdict.entry.entry import PersonaVerdictEntry
from hscaffold.model.module.qa.verdict.model import VerdictModel
from hscaffold.model.module.qa.verdict.verdict import RunVerdict
from hscaffold.module.qa.verdict.rule.tally.tally import VerdictTally


def an_outcome(
    kind: FindingKind,
    severity: Optional[Severity] = None,
    impact: Optional[Impact] = None,
    status: TriageStatus = TriageStatus.CLASSIFIED,
) -> TriageOutcome:
    return TriageOutcome(
        candidate="candidate-1",
        status=status,
        kind=kind if status is TriageStatus.CLASSIFIED else None,
        persona="buyer",
        severity=severity,
        impact=impact,
        spec_refs=["UC-F8-02"],
        quote="A quotation of the specification." if kind is FindingKind.BUG else None,
        intermittent=False,
    )


def a_manifest(delivers: List[str]) -> ReleaseManifest:
    return ReleaseManifest.model_validate(
        {"release": "2026.1", "build": "build-42", "spec-checksum": "a" * 64, "delivers": delivers}
    )


def a_scenario(spec_refs: List[str], status: str, number: int = 1) -> QaScenario:
    return QaScenario.model_validate(
        {
            "id": f"SC-1.4-TECH-{number:04d}",
            "title": "A closed order refuses new lines",
            "kind": "rule",
            "persona": "field-technician",
            "release": "1.4",
            "spec-refs": spec_refs,
            "rule-refs": ["R-A1-07"],
            "fixtures": ["company-small"],
            "surface": "gui",
            "given": ["The technician is signed in"],
            "when": ["The technician adds a line to a closed order"],
            "then": ["The order is refused (UC-A1-04)"],
            "oracle": "state",
            "severity-if-failed": "S1",
            "script": "qa/scripts/1.4/test_sc_0042.py",
            "status": status,
        }
    )


class TestVerdictTally:
    def test_bugs_are_counted_by_severity(self) -> None:
        outcomes = [an_outcome(FindingKind.BUG, Severity.S2), an_outcome(FindingKind.BUG, Severity.S1)] * 2
        assert VerdictTally().counts(outcomes) == [
            FindingCount(kind=FindingKind.BUG, rating="S1", count=2),
            FindingCount(kind=FindingKind.BUG, rating="S2", count=2),
        ]

    def test_usability_issues_are_counted_by_impact(self) -> None:
        outcomes = [an_outcome(FindingKind.USABILITY_ISSUE, impact=Impact.HIGH)]
        assert VerdictTally().counts(outcomes) == [
            FindingCount(kind=FindingKind.USABILITY_ISSUE, rating="high", count=1)
        ]

    def test_the_other_kinds_are_counted_as_unrated(self) -> None:
        outcomes = [an_outcome(FindingKind.AMBIGUITY), an_outcome(FindingKind.TEST_DEFECT)]
        assert VerdictTally().counts(outcomes) == [
            FindingCount(kind=FindingKind.AMBIGUITY, rating=VerdictModel.UNRATED, count=1),
            FindingCount(kind=FindingKind.TEST_DEFECT, rating=VerdictModel.UNRATED, count=1),
        ]

    def test_a_triage_failed_outcome_is_left_out(self) -> None:
        outcomes = [an_outcome(FindingKind.BUG, status=TriageStatus.TRIAGE_FAILED)]
        assert VerdictTally().counts(outcomes) == []

    def test_no_outcome_gives_no_count(self) -> None:
        assert VerdictTally().counts([]) == []

    def test_counts_are_sorted_by_kind_then_rating(self) -> None:
        outcomes = [
            an_outcome(FindingKind.USABILITY_ISSUE, impact=Impact.LOW),
            an_outcome(FindingKind.BUG, Severity.S3),
            an_outcome(FindingKind.BUG, Severity.S1),
        ]
        counts = VerdictTally().counts(outcomes)
        assert [(item.kind, item.rating) for item in counts] == [
            (FindingKind.BUG, "S1"),
            (FindingKind.BUG, "S3"),
            (FindingKind.USABILITY_ISSUE, "low"),
        ]

    def test_coverage_counts_only_accepted_scenarios_on_delivered_items(self) -> None:
        manifest = a_manifest(["UC-F8-02", "BR-F8-03", "UC-F8-04"])
        scenarios = [
            a_scenario(["UC-F8-02", "UC-F8-09"], "accepted", 1),
            a_scenario(["BR-F8-03"], "candidate", 2),
            a_scenario(["UC-F8-04"], ScenarioStatus.DRAFT.value, 3),
        ]
        coverage = VerdictTally().coverage(scenarios, manifest)
        assert (coverage.covered, coverage.delivered) == (1, 3)

    def test_an_item_cited_by_several_accepted_scenarios_is_covered_once(self) -> None:
        scenarios = [a_scenario(["UC-F8-02"], "accepted", 1), a_scenario(["UC-F8-02"], "accepted", 2)]
        coverage = VerdictTally().coverage(scenarios, a_manifest(["UC-F8-02", "BR-F8-03"]))
        assert (coverage.covered, coverage.delivered) == (1, 2)

    def test_the_counts_and_coverage_are_accepted_by_a_run_verdict(self) -> None:
        tally = VerdictTally()
        counts: Dict[FindingKind, Dict[str, int]] = {}
        for item in tally.counts([an_outcome(FindingKind.BUG, Severity.S2), an_outcome(FindingKind.AMBIGUITY)]):
            counts.setdefault(item.kind, {})[item.rating] = item.count
        coverage = tally.coverage([a_scenario(["UC-F8-02"], "accepted")], a_manifest(["UC-F8-02", "BR-F8-03"]))
        verdict = RunVerdict(
            run_id="1.4-7c21e0a94b1f-a1",
            run_key="7c21e0a94b1f",
            script_results=[],
            persona_verdicts=[PersonaVerdictEntry(persona_id="buyer", verdict=PersonaVerdict.USABLE)],
            release_status=ReleaseStatus.PASS,
            degraded=False,
            counts=FindingCounts.model_validate({kind.value: value for kind, value in counts.items()}),
            coverage=coverage,
        )
        assert verdict.counts == FindingCounts.model_validate({kind.value: value for kind, value in counts.items()})
