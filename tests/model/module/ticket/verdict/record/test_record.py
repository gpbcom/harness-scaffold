from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.verdict.check.check import VerdictCheck
from hscaffold.model.module.ticket.verdict.record.exception import (
    SEInvalidVerdictRecordException,
    SEVerdictRecordInvalidChecks,
    SEVerdictRecordInvalidPassed,
    SEVerdictRecordInvalidTicket,
    SEVerdictRecordPassedMismatch,
)
from hscaffold.model.module.ticket.verdict.record.record import VerdictRecord


def check_data(name: str = "lint", status: str = "passed") -> Dict[str, JsonValue]:
    return {"name": name, "status": status}


def valid_data() -> Dict[str, JsonValue]:
    return {"ticket": "T5.24", "passed": True, "checks": [check_data()]}


class TestVerdictRecord:
    def test_defaults(self) -> None:
        record = VerdictRecord.model_validate(valid_data())

        assert record.passed is True
        assert VerdictRecord.TICKET_PATTERN == r"^T\d+\.\d{2}$"
        for field in ("ticket", "passed", "checks"):
            assert VerdictRecord.model_fields[field].is_required()

    def test_full_valid_construction(self) -> None:
        check = VerdictCheck.model_validate(check_data("tests", "skipped"))

        record = VerdictRecord.model_validate(
            {"ticket": " T5.24 ", "passed": True, "checks": [check, check_data("lint")]}
        )

        assert record.ticket == "T5.24"
        assert record.checks[0] == check
        assert isinstance(record.checks[1], VerdictCheck)

    def test_none_becomes_the_default(self) -> None:
        data = valid_data()
        data["checks"] = None

        with pytest.raises(SEVerdictRecordInvalidChecks):
            VerdictRecord.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("ticket", "", SEVerdictRecordInvalidTicket),
            ("ticket", None, SEVerdictRecordInvalidTicket),
            ("ticket", 5, SEVerdictRecordInvalidTicket),
            ("ticket", "T5", SEVerdictRecordInvalidTicket),
            ("ticket", "T5.5", SEVerdictRecordInvalidTicket),
            ("ticket", "t5.24", SEVerdictRecordInvalidTicket),
            ("ticket", "T5.244", SEVerdictRecordInvalidTicket),
            ("passed", None, SEVerdictRecordInvalidPassed),
            ("passed", "true", SEVerdictRecordInvalidPassed),
            ("passed", 1, SEVerdictRecordInvalidPassed),
            ("checks", [], SEVerdictRecordInvalidChecks),
            ("checks", None, SEVerdictRecordInvalidChecks),
            ("checks", "lint", SEVerdictRecordInvalidChecks),
            ("checks", [5], SEVerdictRecordInvalidChecks),
            ("checks", [{"name": "lint"}], SEVerdictRecordInvalidChecks),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            VerdictRecord.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            VerdictRecord.model_validate(data)

    def test_round_trip(self) -> None:
        record = VerdictRecord.model_validate(
            {
                "ticket": "T5.24",
                "passed": False,
                "checks": [
                    {"name": "lint", "status": "passed", "exit-code": 0},
                    {"name": "tests", "status": "timed-out", "output": "out/tests.txt"},
                ],
            }
        )

        dumped = record.model_dump(by_alias=True, mode="json")

        assert dumped["checks"][1]["status"] == "timed-out"
        assert VerdictRecord.model_validate(dumped) == record
        assert VerdictRecord.model_validate_json(record.model_dump_json()) == record

    @pytest.mark.parametrize("status", ["failed", "timed-out"])
    def test_a_passed_record_holding_a_failing_check_is_refused(self, status: str) -> None:
        with pytest.raises(SEVerdictRecordPassedMismatch):
            VerdictRecord.model_validate(
                {"ticket": "T5.24", "passed": True, "checks": [check_data(), check_data("tests", status)]}
            )

    def test_a_record_that_did_not_pass_may_hold_only_passing_checks(self) -> None:
        record = VerdictRecord.model_validate({"ticket": "T5.24", "passed": False, "checks": [check_data()]})

        assert record.failing == []

    def test_a_passed_record_may_hold_skipped_checks(self) -> None:
        record = VerdictRecord.model_validate(
            {"ticket": "T5.24", "passed": True, "checks": [check_data("ui", "skipped")]}
        )

        assert record.failing == []

    def test_failing_keeps_the_order_of_the_checks(self) -> None:
        record = VerdictRecord.model_validate(
            {
                "ticket": "T5.24",
                "passed": False,
                "checks": [
                    check_data("zeta", "failed"),
                    check_data("lint"),
                    check_data("skip", "skipped"),
                    check_data("alpha", "timed-out"),
                ],
            }
        )

        assert [check.name for check in record.failing] == ["zeta", "alpha"]

    @pytest.mark.parametrize(
        "exception",
        [
            SEVerdictRecordInvalidChecks,
            SEVerdictRecordInvalidPassed,
            SEVerdictRecordInvalidTicket,
            SEVerdictRecordPassedMismatch,
        ],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidVerdictRecordException)
        assert issubclass(SEInvalidVerdictRecordException, SEInvalidModelException)

    def test_the_model_is_frozen(self) -> None:
        record = VerdictRecord.model_validate(valid_data())

        with pytest.raises(ValidationError):
            record.passed = False
