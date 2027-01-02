from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime, timedelta
from typing import Dict, Type, Union

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.done.enums import DoneStatus
from hscaffold.model.module.ticket.done.failure.failure import DoneFailure
from hscaffold.model.module.ticket.done.verdict.exception import (
    SEDoneVerdictEndedBeforeStarted,
    SEDoneVerdictInvalidDuration,
    SEDoneVerdictInvalidEnded,
    SEDoneVerdictInvalidEvidence,
    SEDoneVerdictInvalidExitCode,
    SEDoneVerdictInvalidFailures,
    SEDoneVerdictInvalidName,
    SEDoneVerdictInvalidReason,
    SEDoneVerdictInvalidSlotWait,
    SEDoneVerdictInvalidStarted,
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
        assert verdict.started is None
        assert verdict.ended is None
        assert verdict.duration_s is None
        assert verdict.slot_wait_s == 0.0
        assert DoneVerdict.DURATION_S_MIN == 0.0
        assert DoneVerdict.SLOT_WAIT_S_MIN == 0.0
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
                "started": "2027-01-02T11:00:00+01:00",
                "ended": datetime(2027, 1, 2, 10, 0, 30, tzinfo=UTC),
                "duration-s": 30,
                "slot-wait-s": 2,
            }
        )

        assert verdict.name == "lint"
        assert verdict.status is DoneStatus.FAILED
        assert verdict.exit_code == 1
        assert verdict.evidence == "lint.txt"
        assert verdict.reason == "Ruff."
        assert verdict.failures[0] == failure
        assert isinstance(verdict.failures[1], DoneFailure)
        assert verdict.started == datetime(2027, 1, 2, 10, 0, 0, tzinfo=UTC)
        assert verdict.started.utcoffset() == timedelta(0)
        assert verdict.ended == datetime(2027, 1, 2, 10, 0, 30, tzinfo=UTC)
        assert isinstance(verdict.duration_s, float)
        assert verdict.duration_s == 30.0
        assert isinstance(verdict.slot_wait_s, float)
        assert verdict.slot_wait_s == 2.0

    def test_none_becomes_the_default(self) -> None:
        data = valid_data()
        data.update({"exit-code": None, "evidence": None, "reason": None, "failures": None})
        data.update({"started": None, "ended": None, "duration-s": None, "slot-wait-s": None})

        verdict = DoneVerdict.model_validate(data)

        assert verdict.exit_code is None
        assert verdict.evidence is None
        assert verdict.reason == ""
        assert verdict.failures == []
        assert verdict.started is None
        assert verdict.ended is None
        assert verdict.duration_s is None
        assert verdict.slot_wait_s == 0.0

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
            ("started", "2027-01-02T10:00:00", SEDoneVerdictInvalidStarted),
            ("started", datetime(2027, 1, 2, 10, 0, 0), SEDoneVerdictInvalidStarted),
            ("started", "yesterday", SEDoneVerdictInvalidStarted),
            ("started", "", SEDoneVerdictInvalidStarted),
            ("started", 5, SEDoneVerdictInvalidStarted),
            ("started", True, SEDoneVerdictInvalidStarted),
            ("ended", "2027-01-02T10:00:00", SEDoneVerdictInvalidEnded),
            ("ended", datetime(2027, 1, 2, 10, 0, 0), SEDoneVerdictInvalidEnded),
            ("ended", "later", SEDoneVerdictInvalidEnded),
            ("ended", 5, SEDoneVerdictInvalidEnded),
            ("ended", True, SEDoneVerdictInvalidEnded),
            ("duration-s", True, SEDoneVerdictInvalidDuration),
            ("duration-s", False, SEDoneVerdictInvalidDuration),
            ("duration-s", -1, SEDoneVerdictInvalidDuration),
            ("duration-s", -0.5, SEDoneVerdictInvalidDuration),
            ("duration-s", "1", SEDoneVerdictInvalidDuration),
            ("slot-wait-s", True, SEDoneVerdictInvalidSlotWait),
            ("slot-wait-s", False, SEDoneVerdictInvalidSlotWait),
            ("slot-wait-s", -1, SEDoneVerdictInvalidSlotWait),
            ("slot-wait-s", -0.5, SEDoneVerdictInvalidSlotWait),
            ("slot-wait-s", "1", SEDoneVerdictInvalidSlotWait),
        ],
    )
    def test_rejects_bad_values(
        self, field: str, value: Union[JsonValue, datetime], exception: Type[Exception]
    ) -> None:
        data: Dict[str, Union[JsonValue, datetime]] = dict(valid_data())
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
                "started": "2027-01-02T10:00:00+00:00",
                "ended": "2027-01-02T10:00:01.500000+00:00",
                "duration-s": 1.5,
                "slot-wait-s": 0.25,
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
            SEDoneVerdictEndedBeforeStarted,
            SEDoneVerdictInvalidDuration,
            SEDoneVerdictInvalidEnded,
            SEDoneVerdictInvalidEvidence,
            SEDoneVerdictInvalidExitCode,
            SEDoneVerdictInvalidFailures,
            SEDoneVerdictInvalidName,
            SEDoneVerdictInvalidReason,
            SEDoneVerdictInvalidSlotWait,
            SEDoneVerdictInvalidStarted,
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

    def test_a_verdict_file_written_without_the_times_still_loads(self) -> None:
        verdict = DoneVerdict.model_validate_json('{"name": "lint", "status": "passed", "exit-code": 0}')

        assert verdict.started is None
        assert verdict.ended is None
        assert verdict.duration_s is None
        assert verdict.slot_wait_s == 0.0

    def test_the_times_are_read_and_written_under_kebab_case_keys(self) -> None:
        verdict = DoneVerdict.model_validate_json(
            '{"name": "lint", "status": "passed", "started": "2027-01-02T10:00:00Z",'
            ' "ended": "2027-01-02T10:00:05Z", "duration-s": 5.0, "slot-wait-s": 1.5}'
        )

        written = verdict.model_dump(by_alias=True, mode="json")

        assert verdict.duration_s == 5.0
        assert verdict.slot_wait_s == 1.5
        assert written["duration-s"] == 5.0
        assert written["slot-wait-s"] == 1.5
        assert datetime.fromisoformat(written["started"]) == datetime(2027, 1, 2, 10, 0, 0, tzinfo=UTC)
        assert datetime.fromisoformat(written["ended"]) == datetime(2027, 1, 2, 10, 0, 5, tzinfo=UTC)
        assert "duration_s" not in written
        assert "slot_wait_s" not in written

    @pytest.mark.parametrize("key", ["duration-s", "slot-wait-s"])
    def test_a_duration_or_a_wait_of_zero_is_accepted(self, key: str) -> None:
        data = valid_data()
        data[key] = 0

        assert DoneVerdict.model_validate(data).model_dump(by_alias=True)[key] == 0.0

    @pytest.mark.parametrize(
        ("started", "ended"),
        [
            ("2027-01-02T10:00:01Z", "2027-01-02T10:00:00Z"),
            ("2027-01-02T10:00:00Z", "2027-01-02T10:30:00+01:00"),
        ],
    )
    def test_an_end_before_the_start_is_refused(self, started: str, ended: str) -> None:
        data = valid_data()
        data.update({"started": started, "ended": ended})

        with pytest.raises(SEDoneVerdictEndedBeforeStarted):
            DoneVerdict.model_validate(data)

    @pytest.mark.parametrize("ended", ["2027-01-02T10:00:00Z", "2027-01-02T11:00:00+01:00"])
    def test_an_end_at_the_start_is_accepted(self, ended: str) -> None:
        data = valid_data()
        data.update({"started": "2027-01-02T10:00:00Z", "ended": ended})

        verdict = DoneVerdict.model_validate(data)

        assert verdict.ended == verdict.started

    def test_not_applicable_with_its_times_still_needs_a_reason(self) -> None:
        with pytest.raises(SEDoneVerdictReasonMissing):
            DoneVerdict.model_validate(
                {
                    "name": "ui",
                    "status": "not-applicable",
                    "started": "2027-01-02T10:00:00Z",
                    "ended": "2027-01-02T10:00:01Z",
                    "duration-s": 1.0,
                    "slot-wait-s": 0.0,
                }
            )
