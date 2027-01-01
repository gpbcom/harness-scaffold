from __future__ import annotations

# Standard library imports
import json
from typing import Dict, Optional, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.core.entry.group.group import CountGroup
from hscaffold.model.module.qa.enums import PersonaVerdict, ReleaseStatus
from hscaffold.model.module.qa.verdict.count.kind.kind import FindingCounts
from hscaffold.model.module.qa.verdict.coverage.coverage import VerdictCoverage
from hscaffold.model.module.qa.verdict.entry.entry import PersonaVerdictEntry
from hscaffold.model.module.qa.verdict.enums import ScriptStatus
from hscaffold.model.module.qa.verdict.exception import (
    SEInvalidRunVerdictException,
    SEInvalidVerdictException,
    SERunVerdictDegradedPass,
    SERunVerdictInvalidCost,
    SERunVerdictInvalidCoverage,
    SERunVerdictInvalidDegraded,
    SERunVerdictInvalidProvisional,
    SERunVerdictInvalidRunKey,
    SERunVerdictInvalidScriptResults,
    SERunVerdictNoFinding,
    SERunVerdictRunKeyMismatch,
)
from hscaffold.model.module.qa.verdict.model import VerdictModel
from hscaffold.model.module.qa.verdict.result.result import ScriptResult
from hscaffold.model.module.qa.verdict.verdict import RunVerdict
from hscaffold.module.qa.verdict.store.store import VerdictStore

RUN_ID = "1.4-7c21e0a94b1f-a1"
RUN_KEY = "7c21e0a94b1f"


def a_verdict(changes: Optional[Dict[str, JsonValue]] = None) -> RunVerdict:
    data: Dict[str, JsonValue] = {
        "run-id": RUN_ID,
        "run-key": RUN_KEY,
        "script-results": [],
        "persona-verdicts": {"buyer": "usable"},
        "release-status": "pass",
        "degraded": False,
        "counts": {},
        "coverage": {"covered": 22, "delivered": 25},
    }
    data.update(changes or {})
    return RunVerdict.model_validate(data)


def a_written_verdict() -> Dict[str, JsonValue]:
    return {
        "run-id": RUN_ID,
        "persona-verdicts": {"clerk": "usable", "buyer": "usable-with-workarounds"},
        "release-status": "pass-with-findings",
        "counts": {"bug": {"S4": 2, "S2": 1}, "usability-issue": {"low": 2}},
        "run-key": RUN_KEY,
        "script-results": [],
        "provisional": ["buyer"],
        "degraded": False,
        "coverage": {"covered": 22, "delivered": 25},
        "cost": {"judge": {"model-b": 100, "model-a": 5}, "compiler": {"model-a": 7}},
    }


class TestRunVerdict:
    def test_defaults(self) -> None:
        verdict = a_verdict()
        assert (verdict.provisional, verdict.cost) == ([], None)

    @pytest.mark.parametrize(
        "field",
        ["run-id", "run-key", "script-results", "persona-verdicts", "release-status", "degraded", "counts", "coverage"],
    )
    def test_a_missing_key_is_located_at_the_kebab_case_key(self, field: str) -> None:
        data: Dict[str, JsonValue] = {
            "run-id": RUN_ID,
            "run-key": RUN_KEY,
            "script-results": [],
            "persona-verdicts": {},
            "release-status": "pass",
            "degraded": False,
            "counts": {},
            "coverage": {"covered": 0, "delivered": 0},
        }
        del data[field]
        with pytest.raises(ValidationError) as caught:
            RunVerdict.model_validate(data)
        assert caught.value.errors()[0]["loc"] == (field,)

    def test_a_missing_run_key_is_refused_at_run_key(self) -> None:
        data: Dict[str, JsonValue] = {
            "run-id": RUN_ID,
            "script-results": [],
            "persona-verdicts": {},
            "release-status": "pass",
            "degraded": False,
            "counts": {},
            "coverage": {"covered": 0, "delivered": 0},
        }
        with pytest.raises(ValidationError) as caught:
            RunVerdict.model_validate(data)
        assert [error["loc"] for error in caught.value.errors()] == [("run-key",)]

    def test_a_verdict_is_a_verdict_model(self) -> None:
        assert issubclass(RunVerdict, VerdictModel)

    def test_full_valid_construction(self) -> None:
        verdict = RunVerdict(
            run_id=RUN_ID,
            run_key=RUN_KEY,
            script_results=[ScriptResult(id="sc-login", status=ScriptStatus.PASS, attempts=1)],
            persona_verdicts=[PersonaVerdictEntry(persona_id="buyer", verdict=PersonaVerdict.USABLE_WITH_WORKAROUNDS)],
            provisional=["buyer"],
            release_status=ReleaseStatus.PASS_WITH_FINDINGS,
            degraded=False,
            counts=FindingCounts(bug=[CountEntry(key="S2", count=1)]),
            coverage=VerdictCoverage(covered=22, delivered=25),
            cost=[CountGroup(key="judge", counts=[CountEntry(key="model-a", count=100)])],
        )
        assert verdict.run_key == RUN_KEY
        assert verdict.script_results[0].status is ScriptStatus.PASS
        assert verdict.provisional == ["buyer"]
        assert verdict.coverage.ratio == 0.88
        assert verdict.cost == [CountGroup(key="judge", counts=[CountEntry(key="model-a", count=100)])]
        assert verdict.persona_verdicts == [
            PersonaVerdictEntry(persona_id="buyer", verdict=PersonaVerdict.USABLE_WITH_WORKAROUNDS)
        ]

    def test_none_becomes_the_default(self) -> None:
        verdict = a_verdict({"provisional": None, "cost": None})
        assert (verdict.provisional, verdict.cost) == ([], None)

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("run-key", SERunVerdictInvalidRunKey),
            ("script-results", SERunVerdictInvalidScriptResults),
            ("degraded", SERunVerdictInvalidDegraded),
            ("coverage", SERunVerdictInvalidCoverage),
        ],
    )
    def test_none_for_a_required_field_is_refused(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_verdict({field: None})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("run-key", "", SERunVerdictInvalidRunKey),
            ("run-key", 3, SERunVerdictInvalidRunKey),
            ("run-key", "7C21E0A94B1F", SERunVerdictInvalidRunKey),
            ("run-key", "7c21e0a94b1", SERunVerdictInvalidRunKey),
            ("run-key", "7c21e0a94b1fa", SERunVerdictInvalidRunKey),
            ("run-key", "zzzzzzzzzzzz", SERunVerdictInvalidRunKey),
            ("run-key", "7c21e0a94b2f", SERunVerdictRunKeyMismatch),
            ("script-results", "x", SERunVerdictInvalidScriptResults),
            ("script-results", [3], SERunVerdictInvalidScriptResults),
            ("script-results", [{"id": "a b", "status": "pass", "attempts": 1}], SERunVerdictInvalidScriptResults),
            ("provisional", "buyer", SERunVerdictInvalidProvisional),
            ("provisional", [3], SERunVerdictInvalidProvisional),
            ("provisional", ["ghost"], SERunVerdictInvalidProvisional),
            ("degraded", "yes", SERunVerdictInvalidDegraded),
            ("degraded", 1, SERunVerdictInvalidDegraded),
            ("degraded", 0, SERunVerdictInvalidDegraded),
            ("coverage", 0.88, SERunVerdictInvalidCoverage),
            ("coverage", {"covered": 26, "delivered": 25}, SERunVerdictInvalidCoverage),
            ("coverage", {"covered": -1, "delivered": 25}, SERunVerdictInvalidCoverage),
            ("cost", "judge", SERunVerdictInvalidCost),
            ("cost", ["judge"], SERunVerdictInvalidCost),
            ("cost", [{"key": "judge"}], SERunVerdictInvalidCost),
            ("cost", [{"key": "judge", "counts": [{"key": "model-a", "count": -1}]}], SERunVerdictInvalidCost),
            ("cost", [{"key": "judge", "counts": []}, {"key": "judge", "counts": []}], SERunVerdictInvalidCost),
            ("cost", {"judge": 3}, SERunVerdictInvalidCost),
            ("cost", {"judge": {"model-a": -1}}, SERunVerdictInvalidCost),
            ("cost", {"judge": {"model-a": True}}, SERunVerdictInvalidCost),
            ("cost", {"judge": {"model-a": "1"}}, SERunVerdictInvalidCost),
            ("cost", {3: {"model-a": 1}}, SERunVerdictInvalidCost),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_verdict({field: bad})

    @pytest.mark.parametrize(
        "cost",
        [
            {" judge ": {" model-a ": 100}},
            [CountGroup(key="judge", counts=[CountEntry(key="model-a", count=100)])],
            [{"key": "judge", "counts": [{"key": "model-a", "count": 100}]}],
        ],
    )
    def test_cost_is_read_from_a_mapping_or_from_groups(self, cost: JsonValue) -> None:
        data = a_verdict().model_dump(mode="json", by_alias=True)
        verdict = RunVerdict.model_validate({**data, "cost": cost})
        assert verdict.cost == [CountGroup(key="judge", counts=[CountEntry(key="model-a", count=100)])]

    def test_a_verdict_is_dumped_back_byte_for_byte_in_the_order_of_the_file(self) -> None:
        text = json.dumps(a_written_verdict(), separators=(",", ":"))
        verdict = RunVerdict.model_validate_json(text)
        assert verdict.model_dump_json() == text
        assert verdict.model_dump(mode="json", by_alias=True) == a_written_verdict()

    def test_a_verdict_file_is_written_back_byte_for_byte(self) -> None:
        text = json.dumps(a_written_verdict(), sort_keys=True, indent=2) + "\n"
        verdict = RunVerdict.model_validate_json(text)
        assert VerdictStore().dump(verdict) == text.encode("utf-8")

    def test_a_verdict_without_cost_or_findings_keeps_both_empty(self) -> None:
        dumped = a_verdict().model_dump(mode="json", by_alias=True)
        assert (dumped["counts"], dumped["cost"]) == ({}, None)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_verdict({"colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_verdict().degraded = True

    def test_degraded_true_with_pass_is_refused(self) -> None:
        with pytest.raises(SERunVerdictDegradedPass):
            a_verdict({"degraded": True})

    @pytest.mark.parametrize("status", ["blocked", "aborted"])
    def test_a_degraded_run_may_end_blocked_or_aborted(self, status: str) -> None:
        verdict = a_verdict({"degraded": True, "release-status": status, "persona-verdicts": {"buyer": "not-usable"}})
        assert verdict.degraded is True

    def test_a_missing_run_key_is_refused(self) -> None:
        data: Dict[str, JsonValue] = {
            "run-id": RUN_ID,
            "script-results": [],
            "persona-verdicts": {"buyer": "usable"},
            "release-status": "pass",
            "degraded": False,
            "counts": {},
            "coverage": {"covered": 1, "delivered": 1},
        }
        with pytest.raises(ValidationError) as caught:
            RunVerdict.model_validate(data)
        assert caught.value.errors()[0]["loc"] == ("run-key",)

    def test_a_run_key_that_is_not_the_one_of_the_run_id_is_refused(self) -> None:
        with pytest.raises(SERunVerdictRunKeyMismatch):
            a_verdict({"run-key": "aaaaaaaaaaaa"})

    def test_a_degraded_run_whose_personas_are_all_usable_loads_with_pass_with_findings(self) -> None:
        verdict = a_verdict(
            {
                "degraded": True,
                "release-status": "pass-with-findings",
                "persona-verdicts": {"buyer": "usable", "clerk": "usable"},
            }
        )
        assert (verdict.degraded, verdict.release_status) == (True, ReleaseStatus.PASS_WITH_FINDINGS)

    def test_a_run_not_degraded_needs_a_finding_for_pass_with_findings(self) -> None:
        with pytest.raises(SERunVerdictNoFinding):
            a_verdict({"release-status": "pass-with-findings"})

    def test_a_run_not_degraded_with_a_workaround_persona_is_pass_with_findings(self) -> None:
        verdict = a_verdict(
            {"release-status": "pass-with-findings", "persona-verdicts": {"buyer": "usable-with-workarounds"}}
        )
        assert verdict.release_status is ReleaseStatus.PASS_WITH_FINDINGS

    def test_the_status_still_agrees_with_the_findings(self) -> None:
        with pytest.raises(SEInvalidVerdictException):
            a_verdict({"release-status": "blocked"})

    def test_the_message_of_an_exception_names_the_kebab_case_key(self) -> None:
        with pytest.raises(SERunVerdictRunKeyMismatch) as caught:
            a_verdict({"run-key": "aaaaaaaaaaaa"})
        assert "run-key" in str(caught.value)

    @pytest.mark.parametrize(
        "exception",
        [
            SERunVerdictDegradedPass,
            SERunVerdictInvalidCost,
            SERunVerdictInvalidCoverage,
            SERunVerdictInvalidDegraded,
            SERunVerdictInvalidProvisional,
            SERunVerdictInvalidRunKey,
            SERunVerdictInvalidScriptResults,
            SERunVerdictNoFinding,
            SERunVerdictRunKeyMismatch,
        ],
    )
    def test_each_run_verdict_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidRunVerdictException)
        assert issubclass(SEInvalidRunVerdictException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        verdict = a_verdict(
            {
                "script-results": [{"id": "sc-login", "status": "fail", "attempts": 2, "failed-then": 1}],
                "persona-verdicts": {"buyer": "usable-with-workarounds"},
                "provisional": ["buyer"],
                "release-status": "pass-with-findings",
                "cost": {"judge": {"model-a": 100}},
            }
        )
        dumped = verdict.model_dump(by_alias=True)
        assert "run-key" in dumped
        assert RunVerdict.model_validate(dumped) == verdict
        assert RunVerdict.model_validate_json(verdict.model_dump_json(by_alias=True)) == verdict
