from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.bug.bug import BugReport
from hscaffold.model.module.qa.bug.exception import (
    SEBugReportFingerprintMismatch,
    SEBugReportInvalidQuote,
    SEBugReportNoImpact,
    SEBugReportNoQuote,
    SEBugReportNoScript,
    SEBugReportNoSeverity,
    SEBugReportNoSpecRefs,
    SEBugReportReplayMismatch,
    SEBugReportUnknownSpecRef,
)

BUG_FINGERPRINT = "bug-5c0d2f19a7e3b641"


def a_data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {
        "fingerprint": BUG_FINGERPRINT,
        "kind": "bug",
        "severity": "S1",
        "persona": "field-technician",
        "spec-refs": ["UC-A1-04"],
        "quote": "A line of the specification.",
        "expected": "The page opens.",
        "actual": "The page stays blank.",
        "steps": ["Open the page."],
        "script": "scripts/open-page.py",
        "scenario": "SC-1.4-TECH-0042",
        "rule-refs": ["BR-F8-03"],
        "evidence": [],
        "occurrences": [{"run": "run-0042", "build": "build-7", "date": "2026-12-18"}],
        "replay": f"hscaffold qa replay {BUG_FINGERPRINT}",
        "state": "reported",
    }
    data.update(changes)
    return data


def an_ambiguity(**changes: JsonValue) -> Dict[str, JsonValue]:
    data = a_data(
        fingerprint="amb-5c0d2f19a7e3b641", kind="ambiguity", replay="hscaffold qa replay amb-5c0d2f19a7e3b641"
    )
    for key in ("severity", "spec-refs", "quote", "script"):
        del data[key]
    data.update(changes)
    return data


class TestBugRule:
    @pytest.mark.parametrize(
        ("key", "exception"),
        [
            ("severity", SEBugReportNoSeverity),
            ("spec-refs", SEBugReportNoSpecRefs),
            ("quote", SEBugReportNoQuote),
            ("script", SEBugReportNoScript),
        ],
    )
    def test_a_bug_without_one_of_its_required_parts_is_refused(
        self, key: str, exception: Type[SEInvalidModelException]
    ) -> None:
        data = a_data()
        del data[key]
        with pytest.raises(exception):
            BugReport.model_validate(data)

    def test_a_complete_bug_loads(self) -> None:
        assert BugReport.model_validate(a_data()).fingerprint == BUG_FINGERPRINT

    def test_an_ambiguity_without_severity_spec_refs_quote_or_script_loads(self) -> None:
        assert BugReport.model_validate(an_ambiguity()).kind == "ambiguity"

    def test_a_usability_issue_without_impact_is_refused(self) -> None:
        data = an_ambiguity(
            fingerprint="ux-5c0d2f19a7e3b641", kind="usability-issue", replay="hscaffold qa replay ux-5c0d2f19a7e3b641"
        )
        with pytest.raises(SEBugReportNoImpact):
            BugReport.model_validate(data)

    def test_a_usability_issue_with_an_impact_loads(self) -> None:
        data = an_ambiguity(
            fingerprint="ux-5c0d2f19a7e3b641",
            kind="usability-issue",
            impact="medium",
            replay="hscaffold qa replay ux-5c0d2f19a7e3b641",
        )
        assert BugReport.model_validate(data).kind == "usability-issue"

    def test_a_quote_of_25_words_loads(self) -> None:
        assert BugReport.model_validate(a_data(quote=" ".join(["word"] * 25))).quote is not None

    def test_a_quote_of_26_words_is_refused(self) -> None:
        with pytest.raises(SEBugReportInvalidQuote):
            BugReport.model_validate(a_data(quote=" ".join(["word"] * 26)))

    @pytest.mark.parametrize(
        ("kind", "prefix"),
        [("bug", "bug"), ("usability-issue", "ux"), ("ambiguity", "amb"), ("test-defect", "td")],
    )
    def test_the_fingerprint_prefix_is_the_one_of_the_kind(self, kind: str, prefix: str) -> None:
        fingerprint = f"{prefix}-5c0d2f19a7e3b641"
        data = a_data(kind=kind, impact="low", fingerprint=fingerprint, replay=f"hscaffold qa replay {fingerprint}")
        assert BugReport.model_validate(data).fingerprint == fingerprint

    @pytest.mark.parametrize(
        ("kind", "prefix"),
        [("bug", "ux"), ("usability-issue", "bug"), ("ambiguity", "td"), ("test-defect", "amb")],
    )
    def test_a_fingerprint_prefix_of_another_kind_is_refused(self, kind: str, prefix: str) -> None:
        fingerprint = f"{prefix}-5c0d2f19a7e3b641"
        data = a_data(kind=kind, impact="low", fingerprint=fingerprint, replay=f"hscaffold qa replay {fingerprint}")
        with pytest.raises(SEBugReportFingerprintMismatch):
            BugReport.model_validate(data)

    @pytest.mark.parametrize("prefix", ["bug", "ux", "amb", "td"])
    def test_a_not_yet_delivered_finding_takes_any_of_the_four_prefixes(self, prefix: str) -> None:
        fingerprint = f"{prefix}-5c0d2f19a7e3b641"
        data = an_ambiguity(
            kind="not-yet-delivered", fingerprint=fingerprint, replay=f"hscaffold qa replay {fingerprint}"
        )
        assert BugReport.model_validate(data).fingerprint == fingerprint

    def test_a_replay_command_that_does_not_name_the_fingerprint_is_refused(self) -> None:
        with pytest.raises(SEBugReportReplayMismatch):
            BugReport.model_validate(a_data(replay="hscaffold qa replay bug-0000000000000000"))

    def test_a_bug_citing_an_id_absent_from_the_context_is_refused_and_names_it(self) -> None:
        with pytest.raises(SEBugReportUnknownSpecRef, match="UC-A1-04"):
            BugReport.model_validate(a_data(), context={"known-ids": ["UC-A1-05"]})

    def test_a_bug_citing_known_ids_loads(self) -> None:
        known: List[str] = ["UC-A1-04", "UC-A1-05"]
        assert BugReport.model_validate(a_data(), context={"known-ids": known}).spec_refs == ["UC-A1-04"]

    def test_a_bug_loads_without_a_context(self) -> None:
        changes: Dict[str, JsonValue] = {"spec-refs": ["UC-Z9-99"]}
        assert BugReport.model_validate(a_data(**changes)).spec_refs == ["UC-Z9-99"]

    def test_a_not_yet_delivered_finding_citing_an_absent_id_loads(self) -> None:
        data = a_data(kind="not-yet-delivered")
        assert BugReport.model_validate(data, context={"known-ids": ["UC-A1-05"]}).spec_refs == ["UC-A1-04"]
