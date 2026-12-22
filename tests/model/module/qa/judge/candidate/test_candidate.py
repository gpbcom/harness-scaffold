from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.enums import Severity
from hscaffold.model.module.qa.judge.candidate.candidate import TriageCandidate
from hscaffold.model.module.qa.judge.candidate.exception import (
    SEInvalidTriageCandidateException,
    SETriageCandidateInvalidEvidence,
    SETriageCandidateInvalidId,
    SETriageCandidateInvalidIntermittent,
    SETriageCandidateInvalidPersona,
    SETriageCandidateInvalidReproduced,
    SETriageCandidateInvalidScenario,
    SETriageCandidateInvalidSeverity,
    SETriageCandidateInvalidSource,
    SETriageCandidateInvalidSpecRefs,
    SETriageCandidateNoScenario,
    SETriageCandidateNotReproduced,
)
from hscaffold.model.module.qa.judge.enums import FindingSource


def with_spec_refs(*ids: str) -> Dict[str, JsonValue]:
    refs: List[JsonValue] = list(ids)
    return {"spec-refs": refs}


def a_data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {"id": "CAND-1", "source": "agent", "persona": "field-technician"}
    data.update(changes)
    return data


def a_candidate(**changes: JsonValue) -> TriageCandidate:
    return TriageCandidate.model_validate(a_data(**changes))


class TestTriageCandidate:
    def test_defaults(self) -> None:
        candidate = a_candidate()
        assert candidate.scenario is None
        assert candidate.spec_refs == []
        assert candidate.severity is None
        assert candidate.reproduced is False
        assert candidate.intermittent is False
        assert candidate.evidence == []
        assert TriageCandidate.EVERY_PERSONA == "*"

    @pytest.mark.parametrize("field", ["id", "source", "persona"])
    def test_a_missing_required_key_is_located_at_its_key(self, field: str) -> None:
        data = a_data()
        del data[field]
        with pytest.raises(ValidationError) as caught:
            TriageCandidate.model_validate(data)
        assert caught.value.errors()[0]["loc"] == (field,)

    def test_full_valid_construction(self) -> None:
        candidate = TriageCandidate(
            id="CAND-2",
            source=FindingSource.SCRIPT,
            persona="*",
            scenario="SC-1.4-TECH-0042",
            spec_refs=["UC-A1-04"],
            severity=Severity.S2,
            reproduced=True,
            intermittent=True,
            evidence=["evidence/trace.json"],
        )
        assert candidate.source is FindingSource.SCRIPT
        assert candidate.persona == "*"
        assert candidate.scenario == "SC-1.4-TECH-0042"
        assert candidate.spec_refs == ["UC-A1-04"]
        assert candidate.severity is Severity.S2
        assert candidate.reproduced is True
        assert candidate.intermittent is True
        assert candidate.evidence == ["evidence/trace.json"]

    @pytest.mark.parametrize("source", [source.value for source in FindingSource])
    def test_a_source_is_accepted_as_its_value(self, source: str) -> None:
        assert a_candidate(source=source).source == FindingSource(source)

    @pytest.mark.parametrize(
        ("field", "default"),
        [
            ("scenario", None),
            ("spec-refs", []),
            ("severity", None),
            ("reproduced", False),
            ("intermittent", False),
            ("evidence", []),
        ],
    )
    def test_none_becomes_the_default(self, field: str, default: JsonValue) -> None:
        candidate = a_candidate(**{field: None})
        assert getattr(candidate, field.replace("-", "_")) == default

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("id", "", SETriageCandidateInvalidId),
            ("id", "two words", SETriageCandidateInvalidId),
            ("id", 3, SETriageCandidateInvalidId),
            ("id", None, SETriageCandidateInvalidId),
            ("source", "unknown", SETriageCandidateInvalidSource),
            ("source", 3, SETriageCandidateInvalidSource),
            ("source", None, SETriageCandidateInvalidSource),
            ("persona", "", SETriageCandidateInvalidPersona),
            ("persona", "Field Technician", SETriageCandidateInvalidPersona),
            ("persona", "UPPER", SETriageCandidateInvalidPersona),
            ("persona", None, SETriageCandidateInvalidPersona),
            ("scenario", "", SETriageCandidateInvalidScenario),
            ("scenario", "two words", SETriageCandidateInvalidScenario),
            ("scenario", 3, SETriageCandidateInvalidScenario),
            ("spec-refs", "UC-A1-04", SETriageCandidateInvalidSpecRefs),
            ("spec-refs", ["not an id"], SETriageCandidateInvalidSpecRefs),
            ("spec-refs", ["UC-A1-04", "UC-A1-04"], SETriageCandidateInvalidSpecRefs),
            ("spec-refs", [3], SETriageCandidateInvalidSpecRefs),
            ("severity", "S5", SETriageCandidateInvalidSeverity),
            ("severity", 1, SETriageCandidateInvalidSeverity),
            ("reproduced", "yes", SETriageCandidateInvalidReproduced),
            ("reproduced", 1, SETriageCandidateInvalidReproduced),
            ("intermittent", "yes", SETriageCandidateInvalidIntermittent),
            ("intermittent", 1, SETriageCandidateInvalidIntermittent),
            ("evidence", "evidence/trace.json", SETriageCandidateInvalidEvidence),
            ("evidence", [""], SETriageCandidateInvalidEvidence),
            ("evidence", ["/etc/passwd"], SETriageCandidateInvalidEvidence),
            ("evidence", ["../trace.json"], SETriageCandidateInvalidEvidence),
            ("evidence", ["evidence\\trace.json"], SETriageCandidateInvalidEvidence),
            ("evidence", [3], SETriageCandidateInvalidEvidence),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_candidate(**{field: bad})

    def test_the_message_of_an_exception_names_the_kebab_case_key(self) -> None:
        with pytest.raises(SETriageCandidateInvalidSpecRefs, match="spec-refs"):
            a_candidate(**{"spec-refs": "UC-A1-04"})

    def test_a_reproduced_candidate_with_no_scenario_is_refused(self) -> None:
        with pytest.raises(SETriageCandidateNoScenario):
            a_candidate(reproduced=True)

    def test_a_reproduced_candidate_with_a_scenario_loads(self) -> None:
        assert a_candidate(reproduced=True, scenario="SC-1").reproduced is True

    def test_an_intermittent_candidate_that_is_not_reproduced_is_refused(self) -> None:
        with pytest.raises(SETriageCandidateNotReproduced):
            a_candidate(intermittent=True)

    def test_an_intermittent_reproduced_candidate_loads(self) -> None:
        assert a_candidate(reproduced=True, intermittent=True, scenario="SC-1").intermittent is True

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_candidate().reproduced = True

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_candidate(colour="red")

    def test_the_exceptions_derive_from_the_model_base(self) -> None:
        bases: List[type] = [SETriageCandidateInvalidId, SETriageCandidateNoScenario, SETriageCandidateNotReproduced]
        for exception in bases:
            assert issubclass(exception, SEInvalidTriageCandidateException)
        assert issubclass(SEInvalidTriageCandidateException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        candidate = a_candidate(reproduced=True, scenario="SC-1", **with_spec_refs("UC-A1-04"))
        assert TriageCandidate.model_validate(candidate.model_dump(by_alias=True)) == candidate
        assert TriageCandidate.model_validate_json(candidate.model_dump_json(by_alias=True)) == candidate
