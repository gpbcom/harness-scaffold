from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.engine.managed.drift.finding.enums import DriftState
from hscaffold.model.engine.managed.drift.finding.exception import SEDriftFindingInvalidPath
from hscaffold.model.engine.managed.drift.finding.finding import DriftFinding
from hscaffold.model.engine.managed.drift.report.exception import SEDriftReportInvalidFindings
from hscaffold.model.engine.managed.drift.report.report import DriftReport


def a_finding(path: str, state: DriftState = DriftState.DRIFTED, detail: Optional[str] = None) -> DriftFinding:
    return DriftFinding(path=path, state=state, detail=detail)


class TestDriftReport:
    def test_defaults(self) -> None:
        report = DriftReport()
        assert report.findings == []
        assert report.is_clean is True
        assert report.exit_code == ExitCode.SUCCESS

    def test_full_valid_construction(self) -> None:
        report = DriftReport(findings=[a_finding("a.md"), a_finding("b.md", DriftState.MISSING)])
        assert [finding.path for finding in report.findings] == ["a.md", "b.md"]
        assert report.findings[1].state == DriftState.MISSING

    def test_none_becomes_the_default(self) -> None:
        assert DriftReport.model_validate({"findings": None}).findings == []

    @pytest.mark.parametrize(
        "value",
        [
            "a.md",
            5,
            {"path": "a.md", "state": "drifted"},
            ["a.md"],
            [5],
            [a_finding("a.md"), a_finding("a.md", DriftState.MISSING)],
            [a_finding("a.md"), {"path": "a.md", "state": "missing"}],
        ],
    )
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEDriftReportInvalidFindings):
            DriftReport.model_validate({"findings": value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            DriftReport.model_validate({"findings": [], "colour": "red"})

    def test_round_trip(self) -> None:
        report = DriftReport(findings=[a_finding("a.md"), a_finding("b.md", DriftState.UNREADABLE)])
        assert DriftReport.model_validate(report.model_dump()) == report
        dumped = report.model_dump(mode="json")
        assert dumped["findings"][0]["state"] == "drifted"
        assert DriftReport.model_validate(dumped) == report

    @pytest.mark.parametrize("container", [list, tuple])
    def test_findings_come_back_sorted_by_path_whatever_the_input_order(self, container: type) -> None:
        findings = container([a_finding("c.md"), a_finding("a.md"), a_finding("b.md")])
        report = DriftReport.model_validate({"findings": findings})
        assert [finding.path for finding in report.findings] == ["a.md", "b.md", "c.md"]

    def test_a_dict_item_is_built_into_a_drift_finding(self) -> None:
        item: Dict[str, str] = {"path": "a.md", "state": "missing"}
        report = DriftReport.model_validate({"findings": [item]})
        assert report.findings == [a_finding("a.md", DriftState.MISSING)]

    def test_a_dict_item_with_a_bad_path_raises_the_finding_exception_unchanged(self) -> None:
        with pytest.raises(SEDriftFindingInvalidPath):
            DriftReport.model_validate({"findings": [{"path": "", "state": "drifted"}]})

    def test_a_report_with_one_finding_is_not_clean_and_fails(self) -> None:
        report = DriftReport(findings=[a_finding("a.md")])
        assert report.is_clean is False
        assert report.exit_code == ExitCode.FAILURE
        assert int(report.exit_code) == 1

    def test_the_model_is_frozen(self) -> None:
        report = DriftReport()
        findings: List[DriftFinding] = [a_finding("a.md")]
        with pytest.raises(ValidationError):
            report.findings = findings

    def test_two_drifted_findings_of_one_path_with_distinct_details_are_accepted(self) -> None:
        report = DriftReport(findings=[a_finding("s.json", detail="b"), a_finding("s.json", detail="a")])
        assert sorted(finding.detail or "" for finding in report.findings) == ["a", "b"]
        assert len(report.findings) == 2

    @pytest.mark.parametrize("detail", [None, "permissions.deny"])
    def test_two_findings_of_one_path_with_the_same_detail_are_refused(self, detail: Optional[str]) -> None:
        with pytest.raises(SEDriftReportInvalidFindings):
            DriftReport(findings=[a_finding("s.json", detail=detail), a_finding("s.json", detail=detail)])

    def test_findings_of_several_paths_with_several_keys_come_back_sorted_by_path(self) -> None:
        report = DriftReport(
            findings=[
                a_finding("c.md"),
                a_finding("b.json", detail="y"),
                a_finding("a.md", DriftState.MISSING),
                a_finding("b.json", detail="x"),
            ]
        )
        assert [finding.path for finding in report.findings] == ["a.md", "b.json", "b.json", "c.md"]
