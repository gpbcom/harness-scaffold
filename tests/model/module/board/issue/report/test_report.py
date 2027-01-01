from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.module.board.issue.report.exception import (
    SEInvalidIssueFormReportException,
    SEIssueFormReportInvalidHost,
    SEIssueFormReportInvalidPaths,
    SEIssueFormReportInvalidSkipped,
)
from hscaffold.model.module.board.issue.report.report import IssueFormReport

DEGRADATION = {"operation": "issue forms", "reason": "no forms", "instead": "open an issue by hand"}


class TestIssueFormReport:
    def test_defaults(self) -> None:
        report = IssueFormReport(host="github")
        assert report.host == "github"
        assert report.paths == []
        assert report.skipped == []
        assert report.degradation is None

    def test_full_valid_construction(self) -> None:
        report = IssueFormReport.model_validate(
            {
                "host": " github ",
                "paths": [".github/ISSUE_TEMPLATE/bug.yml", ".github/ISSUE_TEMPLATE/feature.yml"],
                "skipped": {"forms/other.yml": "not a form"},
                "degradation": DEGRADATION,
            }
        )
        assert report.host == "github"
        assert report.paths == [".github/ISSUE_TEMPLATE/bug.yml", ".github/ISSUE_TEMPLATE/feature.yml"]
        assert report.skipped == [TextEntry(key="forms/other.yml", value="not a form")]
        assert report.degradation == Degradation.model_validate(DEGRADATION)

    def test_a_mapping_of_skipped_forms_is_read_into_entries_in_its_order(self) -> None:
        report = IssueFormReport.model_validate({"host": "github", "skipped": {"b": "why", "a": "why"}})
        assert [entry.key for entry in report.skipped] == ["b", "a"]

    @pytest.mark.parametrize(
        "skipped",
        [[TextEntry(key="a", value="why")], [{"key": "a", "value": "why"}]],
    )
    def test_a_list_of_entries_or_of_their_mappings_is_accepted(self, skipped: JsonValue) -> None:
        report = IssueFormReport.model_validate({"host": "github", "skipped": skipped})
        assert report.skipped == [TextEntry(key="a", value="why")]

    @pytest.mark.parametrize(("field", "default"), [("paths", []), ("skipped", []), ("degradation", None)])
    def test_none_becomes_the_default(self, field: str, default: JsonValue) -> None:
        assert getattr(IssueFormReport.model_validate({"host": "github", field: None}), field) == default

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("host", "", SEIssueFormReportInvalidHost),
            ("host", "  ", SEIssueFormReportInvalidHost),
            ("host", 3, SEIssueFormReportInvalidHost),
            ("host", None, SEIssueFormReportInvalidHost),
            ("paths", "a", SEIssueFormReportInvalidPaths),
            ("paths", [""], SEIssueFormReportInvalidPaths),
            ("paths", [3], SEIssueFormReportInvalidPaths),
            ("paths", ["b", "a"], SEIssueFormReportInvalidPaths),
            ("paths", ["a", "a"], SEIssueFormReportInvalidPaths),
            ("skipped", ["a"], SEIssueFormReportInvalidSkipped),
            ("skipped", {"a": ""}, SEIssueFormReportInvalidSkipped),
            ("skipped", {"a": "  "}, SEIssueFormReportInvalidSkipped),
            ("skipped", {"": "reason"}, SEIssueFormReportInvalidSkipped),
            ("skipped", {"a": 3}, SEIssueFormReportInvalidSkipped),
            ("skipped", "a", SEIssueFormReportInvalidSkipped),
            ("skipped", [{"key": "a"}], SEIssueFormReportInvalidSkipped),
            ("skipped", [{"key": "a", "value": "  "}], SEIssueFormReportInvalidSkipped),
            ("skipped", [{"key": "a", "value": "x"}, {"key": "a", "value": "y"}], SEIssueFormReportInvalidSkipped),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            IssueFormReport.model_validate({"host": "github", field: value})
        assert isinstance(raised.value, SEInvalidIssueFormReportException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidIssueFormReportException, ValidationError)):
            IssueFormReport.model_validate({"host": "github", "colour": "red"})

    def test_round_trip(self) -> None:
        report = IssueFormReport.model_validate(
            {"host": "github", "paths": ["a", "b"], "skipped": {"c": "why"}, "degradation": DEGRADATION}
        )
        dumped = report.model_dump(mode="json")
        assert dumped["skipped"] == {"c": "why"}
        assert report.model_dump()["skipped"] == {"c": "why"}
        assert '"skipped":{"c":"why"}' in report.model_dump_json()
        assert dumped["degradation"]["operation"] == "issue forms"
        assert IssueFormReport.model_validate(dumped) == report
        assert IssueFormReport.model_validate_json(report.model_dump_json()) == report

    @pytest.mark.parametrize(
        ("degradation", "expected"),
        [
            (None, False),
            (DEGRADATION, False),
            ({**DEGRADATION, "off": False}, False),
            ({**DEGRADATION, "off": True}, True),
        ],
    )
    def test_off_is_true_only_for_a_degradation_that_is_off(self, degradation: JsonValue, expected: bool) -> None:
        assert IssueFormReport.model_validate({"host": "plain", "degradation": degradation}).off() is expected

    def test_the_model_is_frozen(self) -> None:
        report = IssueFormReport(host="github")
        with pytest.raises(ValidationError):
            report.host = "other"  # type: ignore[misc]
