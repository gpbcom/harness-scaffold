from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.done.enums import DoneStatus
from hscaffold.model.module.ticket.done.failure.failure import DoneFailure
from hscaffold.model.module.ticket.done.verdict.exception import (
    SEDoneVerdictInvalidEvidence,
    SEDoneVerdictInvalidExitCode,
    SEDoneVerdictInvalidFailures,
    SEDoneVerdictInvalidName,
    SEDoneVerdictInvalidReason,
    SEDoneVerdictInvalidStatus,
    SEDoneVerdictReasonMissing,
    SEDoneVerdictStatusMismatch,
    SEInvalidDoneVerdictException,
)
from hscaffold.model.module.ticket.done.verdict.verdict import DoneVerdict


def valid_data() -> Dict[str, JsonValue]:
    return {"name": "lint", "status": "passed", "exit-code": 0}


class TestDoneVerdict:
    def test_defaults(self) -> None:
        verdict = DoneVerdict.model_validate({"name": "merge", "status": "passed"})

        assert verdict.exit_code is None
        assert verdict.evidence is None
        assert verdict.reason == ""
        assert verdict.failures == []
        assert DoneVerdict.model_fields["name"].is_required()
        assert DoneVerdict.model_fields["status"].is_required()

    def test_full_valid_construction(self) -> None:
        failure = DoneFailure.model_validate({"file": "a.py", "line": 2, "message": "Bad."})

        verdict = DoneVerdict.model_validate(
            {
                "name": " lint ",
                "status": DoneStatus.FAILED,
                "exit-code": 1,
                "evidence": " lint.txt ",
                "reason": " Ruff. ",
                "failures": [failure, {"message": "Other."}],
            }
        )

        assert verdict.name == "lint"
        assert verdict.status is DoneStatus.FAILED
        assert verdict.exit_code == 1
        assert verdict.evidence == "lint.txt"
        assert verdict.reason == "Ruff."
        assert verdict.failures[0] == failure
        assert isinstance(verdict.failures[1], DoneFailure)

    def test_none_becomes_the_default(self) -> None:
        data = valid_data()
        data.update({"exit-code": None, "evidence": None, "reason": None, "failures": None})

        verdict = DoneVerdict.model_validate(data)

        assert verdict.exit_code is None
        assert verdict.evidence is None
        assert verdict.reason == ""
        assert verdict.failures == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("name", "", SEDoneVerdictInvalidName),
            ("name", "  ", SEDoneVerdictInvalidName),
            ("name", None, SEDoneVerdictInvalidName),
            ("name", 5, SEDoneVerdictInvalidName),
            ("status", "unknown", SEDoneVerdictInvalidStatus),
            ("status", "PASSED", SEDoneVerdictInvalidStatus),
            ("status", None, SEDoneVerdictInvalidStatus),
            ("status", 5, SEDoneVerdictInvalidStatus),
            ("exit-code", True, SEDoneVerdictInvalidExitCode),
            ("exit-code", "0", SEDoneVerdictInvalidExitCode),
            ("exit-code", 0.5, SEDoneVerdictInvalidExitCode),
            ("evidence", "", SEDoneVerdictInvalidEvidence),
            ("evidence", "  ", SEDoneVerdictInvalidEvidence),
            ("evidence", 5, SEDoneVerdictInvalidEvidence),
            ("reason", 5, SEDoneVerdictInvalidReason),
            ("failures", "bad", SEDoneVerdictInvalidFailures),
            ("failures", [5], SEDoneVerdictInvalidFailures),
            ("failures", [{"line": 0}], SEDoneVerdictInvalidFailures),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            DoneVerdict.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            DoneVerdict.model_validate(data)

    def test_round_trip(self) -> None:
        verdict = DoneVerdict.model_validate(
            {
                "name": "lint",
                "status": "failed",
                "exit-code": 2,
                "evidence": "lint.txt",
                "failures": [{"file": "a.py", "line": 1, "message": "Bad."}],
            }
        )

        assert DoneVerdict.model_validate(verdict.model_dump(by_alias=True)) == verdict
        assert DoneVerdict.model_validate_json(verdict.model_dump_json(by_alias=True)) == verdict

    @pytest.mark.parametrize(("status", "exit_code"), [("failed", 0), ("passed", 1), ("passed", -1)])
    def test_an_exit_code_that_contradicts_the_status_is_refused(self, status: str, exit_code: int) -> None:
        with pytest.raises(SEDoneVerdictStatusMismatch):
            DoneVerdict.model_validate({"name": "lint", "status": status, "exit-code": exit_code})

    @pytest.mark.parametrize("exit_code", [0, 1])
    def test_any_exit_code_with_not_applicable_is_refused(self, exit_code: int) -> None:
        with pytest.raises(SEDoneVerdictStatusMismatch):
            DoneVerdict.model_validate(
                {"name": "lint", "status": "not-applicable", "exit-code": exit_code, "reason": "No code."}
            )

    def test_the_status_mismatch_is_checked_before_the_missing_reason(self) -> None:
        with pytest.raises(SEDoneVerdictStatusMismatch):
            DoneVerdict.model_validate({"name": "lint", "status": "not-applicable", "exit-code": 0})

    @pytest.mark.parametrize("reason", [None, "", "  "])
    def test_not_applicable_without_a_reason_is_refused(self, reason: JsonValue) -> None:
        with pytest.raises(SEDoneVerdictReasonMissing):
            DoneVerdict.model_validate({"name": "lint", "status": "not-applicable", "reason": reason})

    def test_not_applicable_with_a_reason_is_accepted(self) -> None:
        verdict = DoneVerdict.model_validate({"name": "ui", "status": "not-applicable", "reason": "No screen."})

        assert verdict.status is DoneStatus.NOT_APPLICABLE
        assert verdict.reason == "No screen."

    def test_passed_with_no_exit_code_is_accepted(self) -> None:
        assert DoneVerdict.model_validate({"name": "merge", "status": "passed"}).exit_code is None

    def test_failed_with_no_exit_code_is_accepted(self) -> None:
        assert DoneVerdict.model_validate({"name": "merge", "status": "failed"}).status is DoneStatus.FAILED

    @pytest.mark.parametrize(
        "exception",
        [
            SEDoneVerdictInvalidEvidence,
            SEDoneVerdictInvalidExitCode,
            SEDoneVerdictInvalidFailures,
            SEDoneVerdictInvalidName,
            SEDoneVerdictInvalidReason,
            SEDoneVerdictInvalidStatus,
            SEDoneVerdictReasonMissing,
            SEDoneVerdictStatusMismatch,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidDoneVerdictException)
        assert issubclass(SEInvalidDoneVerdictException, SEInvalidModelException)

    def test_the_model_is_frozen(self) -> None:
        verdict = DoneVerdict.model_validate(valid_data())

        with pytest.raises(ValidationError):
            verdict.reason = "x"
