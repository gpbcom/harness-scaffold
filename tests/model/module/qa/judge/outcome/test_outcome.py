from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.enums import FindingKind, Impact, Severity
from hscaffold.model.module.qa.judge.enums import TriageStatus
from hscaffold.model.module.qa.judge.outcome.exception import (
    SEInvalidTriageOutcomeException,
    SETriageOutcomeBugUncited,
    SETriageOutcomeInvalidCandidate,
    SETriageOutcomeInvalidImpact,
    SETriageOutcomeInvalidIntermittent,
    SETriageOutcomeInvalidKind,
    SETriageOutcomeInvalidPersona,
    SETriageOutcomeInvalidQuote,
    SETriageOutcomeInvalidSeverity,
    SETriageOutcomeInvalidSpecRefs,
    SETriageOutcomeInvalidStatus,
    SETriageOutcomeKindMismatch,
    SETriageOutcomeNoImpact,
    SETriageOutcomeNoSeverity,
)
from hscaffold.model.module.qa.judge.outcome.outcome import TriageOutcome


def with_spec_refs(*ids: str) -> Dict[str, JsonValue]:
    refs: List[JsonValue] = list(ids)
    return {"spec-refs": refs}


def a_data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {
        "candidate": "CAND-1",
        "status": "classified",
        "kind": "ambiguity",
        "persona": "field-technician",
    }
    data.update(changes)
    return data


def a_bug_data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data = a_data(kind="bug", severity="S2", **with_spec_refs("UC-A1-04"), quote="A line of the specification.")
    data.update(changes)
    return data


def an_outcome(**changes: JsonValue) -> TriageOutcome:
    return TriageOutcome.model_validate(a_data(**changes))


class TestTriageOutcome:
    def test_defaults(self) -> None:
        outcome = an_outcome()
        assert outcome.severity is None
        assert outcome.impact is None
        assert outcome.spec_refs == []
        assert outcome.quote is None
        assert outcome.intermittent is False
        assert TriageOutcome.QUOTE_WORDS_MAX == 25

    @pytest.mark.parametrize("field", ["candidate", "status", "persona"])
    def test_a_missing_required_key_is_located_at_its_key(self, field: str) -> None:
        data = a_data()
        del data[field]
        with pytest.raises(ValidationError) as caught:
            TriageOutcome.model_validate(data)
        assert caught.value.errors()[0]["loc"] == (field,)

    def test_full_valid_construction(self) -> None:
        outcome = TriageOutcome(
            candidate="CAND-1",
            status=TriageStatus.CLASSIFIED,
            kind=FindingKind.BUG,
            persona="*",
            severity=Severity.S1,
            impact=Impact.HIGH,
            spec_refs=["UC-A1-04"],
            quote="A line of the specification.",
            intermittent=True,
        )
        assert outcome.status is TriageStatus.CLASSIFIED
        assert outcome.kind is FindingKind.BUG
        assert outcome.persona == "*"
        assert outcome.severity is Severity.S1
        assert outcome.impact is Impact.HIGH
        assert outcome.spec_refs == ["UC-A1-04"]
        assert outcome.intermittent is True

    def test_a_triage_failed_outcome_has_no_kind(self) -> None:
        outcome = an_outcome(status="triage-failed", kind=None)
        assert outcome.status is TriageStatus.TRIAGE_FAILED
        assert outcome.kind is None

    @pytest.mark.parametrize(
        ("field", "default"),
        [
            ("severity", None),
            ("impact", None),
            ("spec-refs", []),
            ("quote", None),
            ("intermittent", False),
        ],
    )
    def test_none_becomes_the_default(self, field: str, default: JsonValue) -> None:
        outcome = an_outcome(**{field: None})
        assert getattr(outcome, field.replace("-", "_")) == default

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("candidate", "", SETriageOutcomeInvalidCandidate),
            ("candidate", "two words", SETriageOutcomeInvalidCandidate),
            ("candidate", None, SETriageOutcomeInvalidCandidate),
            ("status", "unknown", SETriageOutcomeInvalidStatus),
            ("status", 3, SETriageOutcomeInvalidStatus),
            ("status", None, SETriageOutcomeInvalidStatus),
            ("kind", "unknown", SETriageOutcomeInvalidKind),
            ("kind", 3, SETriageOutcomeInvalidKind),
            ("persona", "", SETriageOutcomeInvalidPersona),
            ("persona", "Field Technician", SETriageOutcomeInvalidPersona),
            ("persona", None, SETriageOutcomeInvalidPersona),
            ("severity", "S5", SETriageOutcomeInvalidSeverity),
            ("severity", 1, SETriageOutcomeInvalidSeverity),
            ("impact", "huge", SETriageOutcomeInvalidImpact),
            ("impact", 2, SETriageOutcomeInvalidImpact),
            ("spec-refs", "UC-A1-04", SETriageOutcomeInvalidSpecRefs),
            ("spec-refs", ["not an id"], SETriageOutcomeInvalidSpecRefs),
            ("spec-refs", [3], SETriageOutcomeInvalidSpecRefs),
            ("quote", "", SETriageOutcomeInvalidQuote),
            ("quote", "   ", SETriageOutcomeInvalidQuote),
            ("quote", " ".join(["word"] * 26), SETriageOutcomeInvalidQuote),
            ("quote", 3, SETriageOutcomeInvalidQuote),
            ("intermittent", "yes", SETriageOutcomeInvalidIntermittent),
            ("intermittent", 1, SETriageOutcomeInvalidIntermittent),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            an_outcome(**{field: bad})

    def test_the_message_of_an_exception_names_the_kebab_case_key(self) -> None:
        with pytest.raises(SETriageOutcomeInvalidSpecRefs, match="spec-refs"):
            an_outcome(**{"spec-refs": "UC-A1-04"})

    def test_a_classified_outcome_with_no_kind_is_refused(self) -> None:
        with pytest.raises(SETriageOutcomeKindMismatch):
            an_outcome(kind=None)

    def test_a_triage_failed_outcome_with_a_kind_is_refused(self) -> None:
        with pytest.raises(SETriageOutcomeKindMismatch):
            an_outcome(status="triage-failed")

    def test_a_bug_outcome_with_a_citation_loads(self) -> None:
        assert TriageOutcome.model_validate(a_bug_data()).kind is FindingKind.BUG

    def test_a_bug_outcome_with_no_severity_is_refused(self) -> None:
        with pytest.raises(SETriageOutcomeNoSeverity):
            TriageOutcome.model_validate(a_bug_data(severity=None))

    @pytest.mark.parametrize("missing", ["spec-refs", "quote"])
    def test_a_bug_outcome_with_no_spec_refs_or_no_quote_is_refused(self, missing: str) -> None:
        with pytest.raises(SETriageOutcomeBugUncited):
            TriageOutcome.model_validate(a_bug_data(**{missing: None}))

    def test_a_usability_issue_with_no_impact_is_refused(self) -> None:
        with pytest.raises(SETriageOutcomeNoImpact):
            an_outcome(kind="usability-issue")

    def test_a_usability_issue_with_an_impact_loads(self) -> None:
        assert an_outcome(kind="usability-issue", impact="medium").impact is Impact.MEDIUM

    def test_an_intermittent_bug_loads(self) -> None:
        assert TriageOutcome.model_validate(a_bug_data(intermittent=True)).intermittent is True

    @pytest.mark.parametrize("kind", [kind.value for kind in FindingKind if kind is not FindingKind.BUG])
    def test_an_intermittent_finding_that_is_not_a_bug_is_refused(self, kind: str) -> None:
        with pytest.raises(SETriageOutcomeInvalidIntermittent):
            an_outcome(kind=kind, impact="low", intermittent=True)

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            an_outcome().intermittent = True

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            an_outcome(colour="red")

    def test_the_exceptions_derive_from_the_model_base(self) -> None:
        bases: List[type] = [SETriageOutcomeInvalidKind, SETriageOutcomeKindMismatch, SETriageOutcomeBugUncited]
        for exception in bases:
            assert issubclass(exception, SEInvalidTriageOutcomeException)
        assert issubclass(SEInvalidTriageOutcomeException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        outcome = TriageOutcome.model_validate(a_bug_data())
        assert TriageOutcome.model_validate(outcome.model_dump(by_alias=True)) == outcome
        assert TriageOutcome.model_validate_json(outcome.model_dump_json(by_alias=True)) == outcome
