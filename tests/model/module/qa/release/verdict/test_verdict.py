from __future__ import annotations

# Standard library imports
from typing import Dict, Optional, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.module.qa.enums import PersonaVerdict
from hscaffold.model.module.qa.release.verdict.exception import (
    SEInvalidReleaseVerdictException,
    SEReleaseVerdictInvalidReport,
)
from hscaffold.model.module.qa.release.verdict.verdict import ReleaseVerdict
from hscaffold.model.module.qa.verdict.count.kind.kind import FindingCounts
from hscaffold.model.module.qa.verdict.entry.entry import PersonaVerdictEntry
from hscaffold.model.module.qa.verdict.exception import (
    SEInvalidVerdictException,
    SEVerdictInvalidCounts,
    SEVerdictInvalidPersonaVerdicts,
    SEVerdictInvalidReleaseStatus,
    SEVerdictInvalidRunId,
    SEVerdictStatusMismatch,
)
from hscaffold.model.module.qa.verdict.model import VerdictModel


def a_verdict(changes: Optional[Dict[str, JsonValue]] = None) -> ReleaseVerdict:
    data: Dict[str, JsonValue] = {
        "run-id": "1.4-7c21e0a94b1f-a1",
        "persona-verdicts": {"admin": "usable"},
        "release-status": "pass",
        "counts": {"bug": {"S3": 1}},
        "report": "runs/1.4/report.html",
    }
    data.update(changes or {})
    return ReleaseVerdict.model_validate(data)


class TestReleaseVerdict:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            ReleaseVerdict.model_validate({})

    @pytest.mark.parametrize("key", ["run-id", "persona-verdicts", "release-status", "counts", "report"])
    def test_a_missing_required_key_is_located_at_its_kebab_case_key(self, key: str) -> None:
        data: Dict[str, JsonValue] = {
            "run-id": "1.4-7c21e0a94b1f-a1",
            "persona-verdicts": {"admin": "usable"},
            "release-status": "pass",
            "counts": {},
            "report": "runs/1.4/report.html",
        }
        del data[key]
        with pytest.raises(ValidationError) as caught:
            ReleaseVerdict.model_validate(data)
        assert caught.value.errors()[0]["loc"] == (key,)

    def test_full_valid_construction(self) -> None:
        verdict = a_verdict({"counts": {"bug": {"S3": 1, "S4": 2}, "usability-issue": {"low": 1}}})
        assert verdict.run_id == "1.4-7c21e0a94b1f-a1"
        assert verdict.persona_verdicts == [PersonaVerdictEntry(persona_id="admin", verdict=PersonaVerdict.USABLE)]
        assert verdict.release_status == "pass"
        assert verdict.counts == FindingCounts(
            bug=[CountEntry(key="S3", count=1), CountEntry(key="S4", count=2)],
            usability_issue=[CountEntry(key="low", count=1)],
        )
        assert verdict.report == "runs/1.4/report.html"

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("run-id", SEVerdictInvalidRunId),
            ("persona-verdicts", SEVerdictInvalidPersonaVerdicts),
            ("release-status", SEVerdictInvalidReleaseStatus),
            ("counts", SEVerdictInvalidCounts),
            ("report", SEReleaseVerdictInvalidReport),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_verdict({field: None})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("run-id", "", SEVerdictInvalidRunId),
            ("run-id", 3, SEVerdictInvalidRunId),
            ("run-id", "bad", SEVerdictInvalidRunId),
            ("run-id", "1.4-7c21e0a94b1f", SEVerdictInvalidRunId),
            ("run-id", "1.4-7c21e0a94b-a1", SEVerdictInvalidRunId),
            ("run-id", "1.4-zzzzzzzzzzzz-a1", SEVerdictInvalidRunId),
            ("run-id", "1.4-7c21e0a94b1f-1", SEVerdictInvalidRunId),
            ("persona-verdicts", "usable", SEVerdictInvalidPersonaVerdicts),
            ("persona-verdicts", {"admin": "unknown"}, SEVerdictInvalidPersonaVerdicts),
            ("persona-verdicts", {"admin": 3}, SEVerdictInvalidPersonaVerdicts),
            ("release-status", "unknown", SEVerdictInvalidReleaseStatus),
            ("release-status", "", SEVerdictInvalidReleaseStatus),
            ("release-status", 3, SEVerdictInvalidReleaseStatus),
            ("counts", 3, SEVerdictInvalidCounts),
            ("counts", {"unknown": {"unrated": 1}}, SEVerdictInvalidCounts),
            ("counts", {"bug": {"S5": 1}}, SEVerdictInvalidCounts),
            ("counts", {"bug": {"high": 1}}, SEVerdictInvalidCounts),
            ("counts", {"usability-issue": {"S1": 1}}, SEVerdictInvalidCounts),
            ("counts", {"bug": {"S3": -1}}, SEVerdictInvalidCounts),
            ("counts", {"bug": {"S3": True}}, SEVerdictInvalidCounts),
            ("counts", {"bug": {"S3": "1"}}, SEVerdictInvalidCounts),
            ("report", "", SEReleaseVerdictInvalidReport),
            ("report", "   ", SEReleaseVerdictInvalidReport),
            ("report", 3, SEReleaseVerdictInvalidReport),
            ("report", "/runs/report.html", SEReleaseVerdictInvalidReport),
            ("report", "runs\\report.html", SEReleaseVerdictInvalidReport),
            ("report", "C:/runs/report.html", SEReleaseVerdictInvalidReport),
            ("report", "report.html", SEReleaseVerdictInvalidReport),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_verdict({field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_verdict({"colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_verdict().report = "other/report.html"

    def test_round_trip(self) -> None:
        verdict = a_verdict()
        assert ReleaseVerdict.model_validate(verdict.model_dump(by_alias=True)) == verdict
        assert ReleaseVerdict.model_validate_json(verdict.model_dump_json(by_alias=True)) == verdict

    def test_the_dump_writes_kebab_case_keys(self) -> None:
        dumped = a_verdict().model_dump(by_alias=True)
        assert {"run-id", "persona-verdicts", "release-status", "counts", "report"} <= set(dumped)

    @pytest.mark.parametrize("report", ["runs/1.4/report.html", "a/b.md", "https://ci.example.com/runs/1.4/report"])
    def test_the_report_is_accepted_as_a_relative_path_and_as_an_https_address(self, report: str) -> None:
        assert a_verdict({"report": report}).report == report

    @pytest.mark.parametrize("report", ["/runs/report.html", "runs\\report.html", "https:\\\\ci\\report"])
    def test_the_report_is_refused_as_an_absolute_path_or_with_a_backslash(self, report: str) -> None:
        with pytest.raises(SEReleaseVerdictInvalidReport):
            a_verdict({"report": report})

    @pytest.mark.parametrize("status", ["pass", "pass-with-findings"])
    def test_a_pass_with_an_s1_bug_counted_is_refused(self, status: str) -> None:
        with pytest.raises(SEVerdictStatusMismatch):
            a_verdict({"release-status": status, "counts": {"bug": {"S1": 1}}})

    def test_a_pass_with_a_not_usable_persona_is_refused(self) -> None:
        with pytest.raises(SEVerdictStatusMismatch):
            a_verdict({"persona-verdicts": {"admin": "not-usable"}})

    def test_a_pass_with_a_usable_with_workarounds_persona_is_refused(self) -> None:
        with pytest.raises(SEVerdictStatusMismatch):
            a_verdict({"persona-verdicts": {"admin": "usable-with-workarounds"}})

    def test_a_blocked_release_without_an_s1_bug_or_a_not_usable_persona_is_refused(self) -> None:
        with pytest.raises(SEVerdictStatusMismatch):
            a_verdict({"release-status": "blocked"})

    def test_a_blocked_release_with_a_not_usable_persona_loads(self) -> None:
        verdict = a_verdict({"release-status": "blocked", "persona-verdicts": {"admin": "not-usable"}})
        assert verdict.release_status == "blocked"

    def test_a_blocked_release_with_an_s1_bug_loads(self) -> None:
        assert a_verdict({"release-status": "blocked", "counts": {"bug": {"S1": 1}}}).release_status == "blocked"

    def test_an_aborted_release_loads_with_a_not_usable_persona(self) -> None:
        verdict = a_verdict({"release-status": "aborted", "persona-verdicts": {"admin": "not-usable"}})
        assert verdict.release_status == "aborted"

    def test_a_pass_with_findings_with_a_usable_with_workarounds_persona_loads(self) -> None:
        verdict = a_verdict(
            {"release-status": "pass-with-findings", "persona-verdicts": {"admin": "usable-with-workarounds"}}
        )
        assert verdict.release_status == "pass-with-findings"

    def test_the_event_is_a_verdict_model(self) -> None:
        assert isinstance(a_verdict(), VerdictModel)

    @pytest.mark.parametrize(
        "exception",
        [
            SEVerdictInvalidCounts,
            SEVerdictInvalidPersonaVerdicts,
            SEVerdictInvalidReleaseStatus,
            SEVerdictInvalidRunId,
            SEVerdictStatusMismatch,
        ],
    )
    def test_each_verdict_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidVerdictException)
        assert issubclass(SEInvalidVerdictException, SEInvalidModelException)

    def test_the_report_exception_derives_from_the_model_base(self) -> None:
        assert issubclass(SEReleaseVerdictInvalidReport, SEInvalidReleaseVerdictException)
        assert issubclass(SEInvalidReleaseVerdictException, SEInvalidModelException)
