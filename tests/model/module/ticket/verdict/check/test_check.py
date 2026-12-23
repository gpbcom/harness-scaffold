from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.done.failure.failure import DoneFailure
from hscaffold.model.module.ticket.verdict.check.check import VerdictCheck
from hscaffold.model.module.ticket.verdict.check.exception import (
    SEInvalidVerdictCheckException,
    SEVerdictCheckInvalidCommand,
    SEVerdictCheckInvalidExitCode,
    SEVerdictCheckInvalidFailures,
    SEVerdictCheckInvalidName,
    SEVerdictCheckInvalidOutput,
    SEVerdictCheckInvalidReason,
    SEVerdictCheckInvalidStatus,
    SEVerdictCheckStatusMismatch,
)
from hscaffold.model.module.ticket.verdict.enums import CheckStatus


def valid_data() -> Dict[str, JsonValue]:
    return {"name": "lint", "status": "passed"}


class TestVerdictCheck:
    def test_defaults(self) -> None:
        check = VerdictCheck.model_validate(valid_data())

        assert check.command == []
        assert check.exit_code is None
        assert check.output is None
        assert check.reason == ""
        assert check.failures == []
        assert VerdictCheck.model_fields["name"].is_required()
        assert VerdictCheck.model_fields["status"].is_required()

    def test_full_valid_construction(self) -> None:
        failure = DoneFailure.model_validate({"file": "a.py", "line": 3, "message": "bad"})

        check = VerdictCheck.model_validate(
            {
                "name": " tests ",
                "command": ["uv", "run", "pytest"],
                "exit-code": 1,
                "status": "failed",
                "output": " outputs/tests.txt ",
                "reason": " One test failed. ",
                "failures": [failure, {"message": "other"}],
            }
        )

        assert check.name == "tests"
        assert check.command == ["uv", "run", "pytest"]
        assert check.exit_code == 1
        assert check.status is CheckStatus.FAILED
        assert check.output == "outputs/tests.txt"
        assert check.reason == "One test failed."
        assert check.failures[0] == failure
        assert isinstance(check.failures[1], DoneFailure)

    def test_none_becomes_the_default(self) -> None:
        data = valid_data()
        data["command"] = None
        data["exit-code"] = None
        data["output"] = None
        data["reason"] = None
        data["failures"] = None

        check = VerdictCheck.model_validate(data)

        assert check.command == []
        assert check.exit_code is None
        assert check.output is None
        assert check.reason == ""
        assert check.failures == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("name", "", SEVerdictCheckInvalidName),
            ("name", "  ", SEVerdictCheckInvalidName),
            ("name", None, SEVerdictCheckInvalidName),
            ("name", 5, SEVerdictCheckInvalidName),
            ("command", "pytest", SEVerdictCheckInvalidCommand),
            ("command", [5], SEVerdictCheckInvalidCommand),
            ("command", [None], SEVerdictCheckInvalidCommand),
            ("exit-code", "0", SEVerdictCheckInvalidExitCode),
            ("exit-code", True, SEVerdictCheckInvalidExitCode),
            ("exit-code", 1.5, SEVerdictCheckInvalidExitCode),
            ("status", None, SEVerdictCheckInvalidStatus),
            ("status", "timed_out", SEVerdictCheckInvalidStatus),
            ("status", "unknown", SEVerdictCheckInvalidStatus),
            ("status", 5, SEVerdictCheckInvalidStatus),
            ("output", "", SEVerdictCheckInvalidOutput),
            ("output", "/abs/out.txt", SEVerdictCheckInvalidOutput),
            ("output", "a\\b.txt", SEVerdictCheckInvalidOutput),
            ("output", "../out.txt", SEVerdictCheckInvalidOutput),
            ("output", "a/../b.txt", SEVerdictCheckInvalidOutput),
            ("output", 5, SEVerdictCheckInvalidOutput),
            ("reason", 5, SEVerdictCheckInvalidReason),
            ("reason", ["x"], SEVerdictCheckInvalidReason),
            ("failures", "bad", SEVerdictCheckInvalidFailures),
            ("failures", [5], SEVerdictCheckInvalidFailures),
            ("failures", [{"file": "a.py"}], SEVerdictCheckInvalidFailures),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            VerdictCheck.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            VerdictCheck.model_validate(data)

    def test_round_trip(self) -> None:
        check = VerdictCheck.model_validate(
            {
                "name": "tests",
                "command": ["pytest"],
                "exit-code": 1,
                "status": "failed",
                "output": "out/tests.txt",
                "reason": "Failed.",
                "failures": [{"file": "a.py", "line": 2, "message": "bad"}],
            }
        )

        dumped = check.model_dump(by_alias=True, mode="json")

        assert dumped["exit-code"] == 1
        assert dumped["status"] == "failed"
        assert VerdictCheck.model_validate(dumped) == check
        assert VerdictCheck.model_validate_json(check.model_dump_json()) == check

    @pytest.mark.parametrize("exit_code", [1, 2, -1, 124])
    def test_a_passed_check_with_a_non_zero_exit_code_is_refused(self, exit_code: int) -> None:
        with pytest.raises(SEVerdictCheckStatusMismatch):
            VerdictCheck.model_validate({"name": "lint", "status": "passed", "exit-code": exit_code})

    @pytest.mark.parametrize("exit_code", [None, 0])
    def test_a_passed_check_with_no_or_zero_exit_code_is_accepted(self, exit_code: int) -> None:
        check = VerdictCheck.model_validate({"name": "lint", "status": "passed", "exit-code": exit_code})

        assert check.failing is False

    @pytest.mark.parametrize(
        ("status", "failing"),
        [("failed", True), ("timed-out", True), ("passed", False), ("skipped", False)],
    )
    def test_only_a_failed_or_timed_out_check_is_failing(self, status: str, failing: bool) -> None:
        check = VerdictCheck.model_validate({"name": "lint", "status": status})

        assert check.failing is failing

    def test_a_failed_check_may_carry_any_exit_code(self) -> None:
        check = VerdictCheck.model_validate({"name": "lint", "status": "failed", "exit-code": 0})

        assert check.failing is True

    @pytest.mark.parametrize(
        "exception",
        [
            SEVerdictCheckInvalidCommand,
            SEVerdictCheckInvalidExitCode,
            SEVerdictCheckInvalidFailures,
            SEVerdictCheckInvalidName,
            SEVerdictCheckInvalidOutput,
            SEVerdictCheckInvalidReason,
            SEVerdictCheckInvalidStatus,
            SEVerdictCheckStatusMismatch,
        ],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidVerdictCheckException)
        assert issubclass(SEInvalidVerdictCheckException, SEInvalidModelException)

    def test_the_model_is_frozen(self) -> None:
        check = VerdictCheck.model_validate(valid_data())

        with pytest.raises(ValidationError):
            check.name = "x"
