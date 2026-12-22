from __future__ import annotations

from typing import List, Optional

import pytest

from hscaffold.model.module.qa.enums import FindingKind, PersonaVerdict, Severity
from hscaffold.model.module.qa.judge.enums import MissionOutcome, TriageStatus
from hscaffold.model.module.qa.judge.outcome.outcome import TriageOutcome
from hscaffold.model.module.qa.persona.persona import QaPersona
from hscaffold.model.module.qa.release.manifest.manifest import ReleaseManifest
from hscaffold.module.qa.verdict.exception import SEVerdictInputMissing
from hscaffold.module.qa.verdict.rule.persona.persona import PersonaVerdictRule


def a_persona(spec_refs: Optional[List[str]] = None) -> QaPersona:
    return QaPersona.model_validate(
        {
            "id": "field-technician",
            "spec-name": "Field technician",
            "spec-refs": spec_refs if spec_refs is not None else ["UC-F8-02", "BR-F8-03"],
            "kind": "direct",
            "surfaces": ["gui"],
            "skill": "intermediate",
            "status": "approved",
        }
    )


def a_manifest(delivers: Optional[List[str]] = None) -> ReleaseManifest:
    return ReleaseManifest.model_validate(
        {
            "release": "2026.1",
            "build": "build-42",
            "spec-checksum": "a" * 64,
            "delivers": delivers if delivers is not None else ["UC-F8-02", "BR-F8-03"],
        }
    )


def a_bug(
    severity: Severity, persona: str = "field-technician", spec_refs: Optional[List[str]] = None
) -> TriageOutcome:
    return TriageOutcome(
        candidate="candidate-1",
        status=TriageStatus.CLASSIFIED,
        kind=FindingKind.BUG,
        persona=persona,
        severity=severity,
        spec_refs=spec_refs if spec_refs is not None else ["UC-F8-02"],
        quote="A quotation of the specification.",
        intermittent=False,
    )


class TestPersonaVerdictRule:
    def test_the_delivered_items_are_the_persona_refs_the_manifest_lists_sorted(self) -> None:
        persona = a_persona(["UC-F8-04", "BR-F8-03", "UC-F8-02"])
        manifest = a_manifest(["UC-F8-04", "UC-F8-02"])
        assert PersonaVerdictRule().delivered(persona, manifest) == ["UC-F8-02", "UC-F8-04"]

    @pytest.mark.parametrize("mission", [None, MissionOutcome.SUCCEEDED, MissionOutcome.FAILED])
    def test_a_persona_with_no_delivered_item_is_not_applicable_even_with_no_mission(
        self, mission: Optional[MissionOutcome]
    ) -> None:
        verdict = PersonaVerdictRule().verdict(a_persona(), a_manifest(["UC-F8-09"]), mission, False, [])
        assert verdict is PersonaVerdict.NOT_APPLICABLE

    def test_a_missing_mission_is_refused_and_no_verdict_is_guessed(self) -> None:
        with pytest.raises(SEVerdictInputMissing):
            PersonaVerdictRule().verdict(a_persona(), a_manifest(), None, False, [])

    @pytest.mark.parametrize("mission", [MissionOutcome.FAILED, MissionOutcome.BLOCKED])
    def test_a_failed_or_blocked_mission_is_not_usable(self, mission: MissionOutcome) -> None:
        verdict = PersonaVerdictRule().verdict(a_persona(), a_manifest(), mission, False, [])
        assert verdict is PersonaVerdict.NOT_USABLE

    @pytest.mark.parametrize("persona", ["field-technician", "*"])
    def test_an_s1_bug_on_a_delivered_item_of_the_persona_is_not_usable(self, persona: str) -> None:
        outcomes = [a_bug(Severity.S1, persona=persona)]
        verdict = PersonaVerdictRule().verdict(a_persona(), a_manifest(), MissionOutcome.SUCCEEDED, False, outcomes)
        assert verdict is PersonaVerdict.NOT_USABLE

    def test_an_s1_bug_on_another_persona_leaves_this_persona_usable(self) -> None:
        outcomes = [a_bug(Severity.S1, persona="buyer")]
        verdict = PersonaVerdictRule().verdict(a_persona(), a_manifest(), MissionOutcome.SUCCEEDED, False, outcomes)
        assert verdict is PersonaVerdict.USABLE

    def test_an_s1_bug_on_an_item_that_is_not_delivered_is_ignored(self) -> None:
        outcomes = [a_bug(Severity.S1, spec_refs=["UC-F8-09"])]
        verdict = PersonaVerdictRule().verdict(a_persona(), a_manifest(), MissionOutcome.SUCCEEDED, False, outcomes)
        assert verdict is PersonaVerdict.USABLE

    @pytest.mark.parametrize(
        ("mission", "workaround", "severity"),
        [
            (MissionOutcome.SUCCEEDED, True, None),
            (MissionOutcome.SUCCEEDED, False, Severity.S2),
            (MissionOutcome.PARTLY, False, None),
            (MissionOutcome.PARTLY, True, Severity.S2),
        ],
    )
    def test_workaround_friction_an_s2_bug_or_a_partly_mission_is_usable_with_workarounds(
        self, mission: MissionOutcome, workaround: bool, severity: Optional[Severity]
    ) -> None:
        outcomes = [a_bug(severity)] if severity is not None else []
        verdict = PersonaVerdictRule().verdict(a_persona(), a_manifest(), mission, workaround, outcomes)
        assert verdict is PersonaVerdict.USABLE_WITH_WORKAROUNDS

    def test_a_succeeded_mission_without_friction_or_bug_is_usable(self) -> None:
        verdict = PersonaVerdictRule().verdict(a_persona(), a_manifest(), MissionOutcome.SUCCEEDED, False, [])
        assert verdict is PersonaVerdict.USABLE

    def test_the_same_inputs_give_the_same_verdict(self) -> None:
        rule = PersonaVerdictRule()
        outcomes = [a_bug(Severity.S2)]
        first = rule.verdict(a_persona(), a_manifest(), MissionOutcome.PARTLY, False, outcomes)
        assert rule.verdict(a_persona(), a_manifest(), MissionOutcome.PARTLY, False, outcomes) is first
