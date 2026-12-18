from __future__ import annotations

# Standard library imports
from datetime import date
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.bug.bug import BugReport
from hscaffold.model.module.qa.bug.enums import BugState
from hscaffold.model.module.qa.bug.exception import (
    SEBugReportInvalidActual,
    SEBugReportInvalidEvidence,
    SEBugReportInvalidExpected,
    SEBugReportInvalidFingerprint,
    SEBugReportInvalidImpact,
    SEBugReportInvalidIntermittent,
    SEBugReportInvalidKind,
    SEBugReportInvalidOccurrences,
    SEBugReportInvalidPersona,
    SEBugReportInvalidQuote,
    SEBugReportInvalidRemote,
    SEBugReportInvalidReplay,
    SEBugReportInvalidRuleRefs,
    SEBugReportInvalidScenario,
    SEBugReportInvalidScript,
    SEBugReportInvalidSeverity,
    SEBugReportInvalidSpecRefs,
    SEBugReportInvalidState,
    SEBugReportInvalidSteps,
    SEInvalidBugReportException,
)
from hscaffold.model.module.qa.bug.occurrence.occurrence import BugOccurrence
from hscaffold.model.module.qa.enums import FindingKind, Impact, Severity

FINGERPRINT = "amb-5c0d2f19a7e3b641"


def a_data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {
        "fingerprint": FINGERPRINT,
        "kind": "ambiguity",
        "persona": "field-technician",
        "expected": "The page opens.",
        "actual": "The page stays blank.",
        "steps": ["Open the page."],
        "scenario": "SC-1.4-TECH-0042",
        "rule-refs": ["BR-F8-03"],
        "evidence": [],
        "occurrences": [{"run": "run-0042", "build": "build-7", "date": "2026-12-18"}],
        "replay": f"hscaffold qa replay {FINGERPRINT}",
        "state": "reported",
    }
    data.update(changes)
    return data


def a_bug(**changes: JsonValue) -> BugReport:
    return BugReport.model_validate(a_data(**changes))


class TestBugReport:
    def test_defaults(self) -> None:
        bug = a_bug()
        assert bug.severity is None
        assert bug.impact is None
        assert bug.spec_refs == []
        assert bug.quote is None
        assert bug.script is None
        assert bug.intermittent is False
        assert bug.remote is None
        assert BugReport.FINGERPRINT_PATTERN == r"^(bug|ux|amb|td)-[0-9a-f]{16}$"
        assert BugReport.QUOTE_WORDS_MAX == 25
        assert BugReport.EVERY_PERSONA == "*"

    @pytest.mark.parametrize(
        "field",
        [
            "fingerprint",
            "kind",
            "persona",
            "expected",
            "actual",
            "steps",
            "scenario",
            "rule-refs",
            "evidence",
            "occurrences",
            "replay",
            "state",
        ],
    )
    def test_a_missing_required_key_is_located_at_its_kebab_case_key(self, field: str) -> None:
        data = a_data()
        del data[field]
        with pytest.raises(ValidationError) as caught:
            BugReport.model_validate(data)
        assert caught.value.errors()[0]["loc"] == (field,)

    def test_full_valid_construction(self) -> None:
        bug = BugReport(
            fingerprint="bug-5c0d2f19a7e3b641",
            kind=FindingKind.BUG,
            severity=Severity.S1,
            impact=Impact.HIGH,
            persona="*",
            spec_refs=["UC-A1-04"],
            quote="A line of the specification.",
            expected="The page opens.",
            actual="The page stays blank.",
            steps=["Open the page.", "Read it."],
            script="scripts/open-page.py",
            scenario="SC-1.4-TECH-0042",
            rule_refs=["BR-F8-03"],
            evidence=["evidence/trace.json", "https://example.test/trace"],
            intermittent=True,
            occurrences=[BugOccurrence(run="run-1", build="build-2", date=date(2026, 12, 18))],
            remote="PROJ-132",
            replay="hscaffold qa replay bug-5c0d2f19a7e3b641",
            state=BugState.REPORTED,
        )
        assert bug.kind is FindingKind.BUG
        assert bug.severity is Severity.S1
        assert bug.impact is Impact.HIGH
        assert bug.persona == "*"
        assert bug.spec_refs == ["UC-A1-04"]
        assert bug.steps == ["Open the page.", "Read it."]
        assert bug.evidence == ["evidence/trace.json", "https://example.test/trace"]
        assert bug.intermittent is True
        assert bug.occurrences[0].run == "run-1"
        assert bug.remote == "PROJ-132"
        assert bug.state is BugState.REPORTED

    def test_a_field_is_read_by_its_python_name_too(self) -> None:
        data = a_data()
        data["rule_refs"] = data.pop("rule-refs")
        assert BugReport.model_validate(data).rule_refs == ["BR-F8-03"]

    @pytest.mark.parametrize(
        ("field", "default"),
        [
            ("severity", None),
            ("impact", None),
            ("spec-refs", []),
            ("quote", None),
            ("script", None),
            ("intermittent", False),
            ("remote", None),
        ],
    )
    def test_none_becomes_the_default(self, field: str, default: JsonValue) -> None:
        bug = a_bug(**{field: None})
        assert getattr(bug, field.replace("-", "_")) == default

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("fingerprint", "", SEBugReportInvalidFingerprint),
            ("fingerprint", "amb-xyz", SEBugReportInvalidFingerprint),
            ("fingerprint", "AMB-5C0D2F19A7E3B641", SEBugReportInvalidFingerprint),
            ("fingerprint", "zzz-5c0d2f19a7e3b641", SEBugReportInvalidFingerprint),
            ("fingerprint", 3, SEBugReportInvalidFingerprint),
            ("fingerprint", None, SEBugReportInvalidFingerprint),
            ("kind", "unknown", SEBugReportInvalidKind),
            ("kind", 3, SEBugReportInvalidKind),
            ("kind", None, SEBugReportInvalidKind),
            ("severity", "S5", SEBugReportInvalidSeverity),
            ("severity", 1, SEBugReportInvalidSeverity),
            ("impact", "huge", SEBugReportInvalidImpact),
            ("impact", 2, SEBugReportInvalidImpact),
            ("persona", "", SEBugReportInvalidPersona),
            ("persona", "Field Technician", SEBugReportInvalidPersona),
            ("persona", "UPPER", SEBugReportInvalidPersona),
            ("persona", None, SEBugReportInvalidPersona),
            ("spec-refs", "UC-A1-04", SEBugReportInvalidSpecRefs),
            ("spec-refs", ["not an id"], SEBugReportInvalidSpecRefs),
            ("spec-refs", [3], SEBugReportInvalidSpecRefs),
            ("quote", "", SEBugReportInvalidQuote),
            ("quote", "   ", SEBugReportInvalidQuote),
            ("quote", " ".join(["word"] * 26), SEBugReportInvalidQuote),
            ("quote", 3, SEBugReportInvalidQuote),
            ("expected", "", SEBugReportInvalidExpected),
            ("expected", 3, SEBugReportInvalidExpected),
            ("expected", None, SEBugReportInvalidExpected),
            ("actual", "", SEBugReportInvalidActual),
            ("actual", 3, SEBugReportInvalidActual),
            ("actual", None, SEBugReportInvalidActual),
            ("steps", [], SEBugReportInvalidSteps),
            ("steps", [""], SEBugReportInvalidSteps),
            ("steps", "Open the page.", SEBugReportInvalidSteps),
            ("steps", None, SEBugReportInvalidSteps),
            ("script", "script.py", SEBugReportInvalidScript),
            ("script", "", SEBugReportInvalidScript),
            ("script", 3, SEBugReportInvalidScript),
            ("scenario", "", SEBugReportInvalidScenario),
            ("scenario", "two words", SEBugReportInvalidScenario),
            ("scenario", None, SEBugReportInvalidScenario),
            ("rule-refs", [], SEBugReportInvalidRuleRefs),
            ("rule-refs", [""], SEBugReportInvalidRuleRefs),
            ("rule-refs", None, SEBugReportInvalidRuleRefs),
            ("evidence", ["not a link"], SEBugReportInvalidEvidence),
            ("evidence", ["ftp://example.test/x"], SEBugReportInvalidEvidence),
            ("evidence", "evidence/trace.json", SEBugReportInvalidEvidence),
            ("evidence", None, SEBugReportInvalidEvidence),
            ("intermittent", "yes", SEBugReportInvalidIntermittent),
            ("intermittent", 1, SEBugReportInvalidIntermittent),
            ("occurrences", [], SEBugReportInvalidOccurrences),
            ("occurrences", [{"run": "", "build": "b", "date": "2026-12-18"}], SEBugReportInvalidOccurrences),
            ("occurrences", None, SEBugReportInvalidOccurrences),
            ("remote", "", SEBugReportInvalidRemote),
            ("remote", 3, SEBugReportInvalidRemote),
            ("replay", "", SEBugReportInvalidReplay),
            ("replay", 3, SEBugReportInvalidReplay),
            ("replay", None, SEBugReportInvalidReplay),
            ("state", "archived", SEBugReportInvalidState),
            ("state", 3, SEBugReportInvalidState),
            ("state", None, SEBugReportInvalidState),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_bug(**{field: bad})

    def test_the_message_of_an_exception_names_the_kebab_case_key(self) -> None:
        with pytest.raises(SEBugReportInvalidRuleRefs, match="rule-refs"):
            a_bug(**{"rule-refs": []})

    @pytest.mark.parametrize("words", [1, 25])
    def test_a_quote_of_at_most_25_words_loads(self, words: int) -> None:
        assert a_bug(quote=" ".join(["word"] * words)).quote == " ".join(["word"] * words)

    @pytest.mark.parametrize("state", [state.value for state in BugState])
    def test_a_state_is_accepted_as_its_value(self, state: str) -> None:
        assert a_bug(state=state).state == BugState(state)

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_bug().state = BugState.CLOSED

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_bug(colour="red")

    def test_the_exceptions_derive_from_the_model_base(self) -> None:
        bases: List[type] = [SEBugReportInvalidActual, SEBugReportInvalidState, SEBugReportInvalidSteps]
        for exception in bases:
            assert issubclass(exception, SEInvalidBugReportException)
        assert issubclass(SEInvalidBugReportException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        bug = a_bug()
        assert BugReport.model_validate(bug.model_dump(by_alias=True)) == bug
        assert BugReport.model_validate_json(bug.model_dump_json(by_alias=True)) == bug
