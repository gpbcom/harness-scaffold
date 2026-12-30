from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.done.report import exception as report_exception
from hscaffold.model.module.ticket.done.report.exception import (
    SEDoneReportInvalidBase,
    SEDoneReportInvalidChanged,
    SEDoneReportInvalidTicket,
    SEDoneReportInvalidVerdicts,
    SEInvalidDoneReportException,
)
from hscaffold.model.module.ticket.done.report.report import DoneReport
from hscaffold.model.module.ticket.done.verdict.verdict import DoneVerdict


def verdict_data(name: str = "lint", status: str = "passed") -> Dict[str, JsonValue]:
    return {"name": name, "status": status}


def not_applicable_data() -> Dict[str, JsonValue]:
    return {"name": "ui", "status": "not-applicable", "reason": "No screen."}


def valid_data() -> Dict[str, JsonValue]:
    return {"ticket": "T5.08", "verdicts": [verdict_data()]}


class TestDoneReport:
    def test_defaults(self) -> None:
        report = DoneReport.model_validate(valid_data())

        assert report.base is None
        assert report.changed == []
        assert report.reused is False
        assert DoneReport.model_fields["ticket"].is_required()
        assert DoneReport.model_fields["verdicts"].is_required()

    def test_full_valid_construction(self) -> None:
        verdict = DoneVerdict.model_validate(verdict_data("tests"))

        report = DoneReport.model_validate(
            {
                "ticket": " T5.08 ",
                "base": " origin/develop ",
                "changed": ["src/a.py", "docs/b.md"],
                "verdicts": [verdict, verdict_data("lint")],
                "reused": True,
            }
        )

        assert report.ticket == "T5.08"
        assert report.base == "origin/develop"
        assert report.changed == ["src/a.py", "docs/b.md"]
        assert report.verdicts[0] == verdict
        assert isinstance(report.verdicts[1], DoneVerdict)
        assert report.reused is True

    def test_none_becomes_the_default(self) -> None:
        data = valid_data()
        data["base"] = None
        data["changed"] = None
        data["reused"] = None

        report = DoneReport.model_validate(data)

        assert report.base is None
        assert report.changed == []
        assert report.reused is False

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("ticket", "", SEDoneReportInvalidTicket),
            ("ticket", "  ", SEDoneReportInvalidTicket),
            ("ticket", None, SEDoneReportInvalidTicket),
            ("ticket", 5, SEDoneReportInvalidTicket),
            ("base", "", SEDoneReportInvalidBase),
            ("base", "  ", SEDoneReportInvalidBase),
            ("base", 5, SEDoneReportInvalidBase),
            ("changed", "a.py", SEDoneReportInvalidChanged),
            ("changed", [""], SEDoneReportInvalidChanged),
            ("changed", ["  "], SEDoneReportInvalidChanged),
            ("changed", [5], SEDoneReportInvalidChanged),
            ("verdicts", [], SEDoneReportInvalidVerdicts),
            ("verdicts", None, SEDoneReportInvalidVerdicts),
            ("verdicts", "lint", SEDoneReportInvalidVerdicts),
            ("verdicts", [5], SEDoneReportInvalidVerdicts),
            ("verdicts", [{"name": "lint"}], SEDoneReportInvalidVerdicts),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            DoneReport.model_validate(data)

    @pytest.mark.parametrize("value", [1, 0, 1.0, "true", "false", "", [], {}])
    def test_rejects_a_reused_that_is_not_a_boolean(self, value: JsonValue) -> None:
        data = valid_data()
        data["reused"] = value

        with pytest.raises(report_exception.SEDoneReportInvalidReused) as caught:
            DoneReport.model_validate(data)

        assert isinstance(caught.value, SEInvalidDoneReportException)

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            DoneReport.model_validate(data)

    def test_round_trip(self) -> None:
        report = DoneReport.model_validate(
            {
                "ticket": "T5.08",
                "base": "origin/develop",
                "changed": ["a.py"],
                "verdicts": [verdict_data("lint"), not_applicable_data()],
                "reused": True,
            }
        )

        assert report.model_dump(by_alias=True)["reused"] is True
        assert DoneReport.model_validate(report.model_dump(by_alias=True)) == report
        assert DoneReport.model_validate_json(report.model_dump_json(by_alias=True)) == report

    def test_a_report_of_passed_and_not_applicable_verdicts_passes(self) -> None:
        report = DoneReport.model_validate(
            {"ticket": "T5.08", "verdicts": [verdict_data("lint"), not_applicable_data()]}
        )

        assert report.passed is True
        assert report.failed == []

    def test_a_report_with_one_failed_verdict_does_not_pass(self) -> None:
        report = DoneReport.model_validate(
            {"ticket": "T5.08", "verdicts": [verdict_data("lint"), verdict_data("tests", "failed")]}
        )

        assert report.passed is False

    def test_failed_keeps_the_order_of_the_verdicts(self) -> None:
        report = DoneReport.model_validate(
            {
                "ticket": "T5.08",
                "verdicts": [
                    verdict_data("zeta", "failed"),
                    verdict_data("lint"),
                    verdict_data("alpha", "failed"),
                ],
            }
        )

        assert [verdict.name for verdict in report.failed] == ["zeta", "alpha"]

    @pytest.mark.parametrize(
        "exception",
        [
            SEDoneReportInvalidBase,
            SEDoneReportInvalidChanged,
            SEDoneReportInvalidTicket,
            SEDoneReportInvalidVerdicts,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidDoneReportException)
        assert issubclass(SEInvalidDoneReportException, SEInvalidModelException)

    def test_the_model_is_frozen(self) -> None:
        report = DoneReport.model_validate(valid_data())

        with pytest.raises(ValidationError):
            report.base = "x"
