from __future__ import annotations

# Standard library imports
from typing import Dict, Type, Union

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.runner.enums import IncidentReason, RunStatus
from hscaffold.model.module.qa.runner.run.input.input import RunInput
from hscaffold.model.module.qa.runner.run.record.exception import (
    SEInvalidRunRecordException,
    SERunRecordInvalidAttempt,
    SERunRecordInvalidDegraded,
    SERunRecordInvalidFailure,
    SERunRecordInvalidIncidentFile,
    SERunRecordInvalidReason,
    SERunRecordInvalidRunId,
    SERunRecordInvalidRunInput,
    SERunRecordInvalidRunKey,
    SERunRecordInvalidStatus,
    SERunRecordNoReason,
    SERunRecordRunIdMismatch,
)
from hscaffold.model.module.qa.runner.run.record.record import RunRecord

CHECKSUM = "0123456789abcdef" * 4
RUN_KEY = "a1b2c3d4e5f6"
EXCEPTIONS: Dict[str, Type[SEInvalidRunRecordException]] = {
    "run-id": SERunRecordInvalidRunId,
    "run-key": SERunRecordInvalidRunKey,
    "run-input": SERunRecordInvalidRunInput,
    "attempt": SERunRecordInvalidAttempt,
    "status": SERunRecordInvalidStatus,
    "degraded": SERunRecordInvalidDegraded,
    "reason": SERunRecordInvalidReason,
    "failure": SERunRecordInvalidFailure,
    "incident-file": SERunRecordInvalidIncidentFile,
}


def an_input() -> Dict[str, JsonValue]:
    return {
        "release": "v1.4.0",
        "build": "build-77",
        "spec-checksum": CHECKSUM,
        "fleet-version": "0.3.0",
        "seed": "seed-42",
    }


def a_data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {
        "run-id": f"v1.4.0-{RUN_KEY}-a1",
        "run-key": RUN_KEY,
        "run-input": an_input(),
        "attempt": 1,
        "status": "completed",
        "degraded": False,
    }
    data.update(changes)
    return data


def an_aborted_data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data = a_data(status="aborted-isolation", reason="code-file", **{"incident-file": "src/app/main.py"})
    data.update(changes)
    return data


class TestRunRecord:
    def test_defaults(self) -> None:
        record = RunRecord.model_validate(a_data())
        assert record.reason is None
        assert record.incident_file is None

    @pytest.mark.parametrize("key", ["run-id", "run-key", "run-input", "attempt", "status", "degraded"])
    def test_a_missing_required_key_is_refused(self, key: str) -> None:
        data = a_data()
        del data[key]
        with pytest.raises(ValidationError):
            RunRecord.model_validate(data)

    def test_full_valid_construction(self) -> None:
        record = RunRecord.model_validate(an_aborted_data(degraded=True))
        assert record.run_id == f"v1.4.0-{RUN_KEY}-a1"
        assert record.run_key == RUN_KEY
        assert isinstance(record.run_input, RunInput)
        assert record.run_input.release == "v1.4.0"
        assert record.attempt == 1
        assert record.status is RunStatus.ABORTED_ISOLATION
        assert record.degraded is True
        assert record.reason is IncidentReason.CODE_FILE
        assert record.incident_file == "src/app/main.py"

    def test_a_run_input_object_is_accepted(self) -> None:
        run_input = RunInput.model_validate(an_input())
        data: Dict[str, Union[JsonValue, RunInput]] = {**a_data(), "run-input": run_input}
        assert RunRecord.model_validate(data).run_input == run_input

    @pytest.mark.parametrize("key", ["reason", "incident-file", "failure"])
    def test_none_becomes_the_default(self, key: str) -> None:
        assert getattr(RunRecord.model_validate(a_data(**{key: None})), key.replace("-", "_")) is None

    @pytest.mark.parametrize(
        ("key", "bad"),
        [
            ("run-id", 3),
            ("run-id", ""),
            ("run-id", "v1.4.0"),
            ("run-id", f"v1.4.0-{RUN_KEY}-a0"),
            ("run-id", f"v1.4.0-{RUN_KEY}-1"),
            ("run-key", 3),
            ("run-key", ""),
            ("run-key", "a1b2c3"),
            ("run-key", "A1B2C3D4E5F6"),
            ("run-key", "a1b2c3d4e5f6a"),
            ("run-input", 3),
            ("run-input", "v1"),
            ("run-input", {"release": "v1"}),
            ("run-input", {**an_input(), "seed": ""}),
            ("attempt", 0),
            ("attempt", -1),
            ("attempt", True),
            ("attempt", "1"),
            ("attempt", 1.5),
            ("status", "paused"),
            ("status", 3),
            ("status", ""),
            ("degraded", 1),
            ("degraded", "false"),
            ("failure", ""),
            ("failure", 3),
            ("reason", "leak"),
            ("reason", 3),
            ("incident-file", 3),
            ("incident-file", ""),
            ("incident-file", "   "),
            ("incident-file", "/etc/passwd"),
            ("incident-file", "../secret.py"),
            ("incident-file", "src\\main.py"),
        ],
    )
    def test_rejects_bad_values(self, key: str, bad: JsonValue) -> None:
        data = an_aborted_data(**{key: bad})
        with pytest.raises(EXCEPTIONS[key]):
            RunRecord.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            RunRecord.model_validate(a_data(colour="red"))

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            RunRecord.model_validate(a_data()).attempt = 2

    def test_the_bounds_are_declared(self) -> None:
        assert RunRecord.RUN_KEY_PATTERN == r"^[0-9a-f]{12}$"
        assert RunRecord.ATTEMPT_MIN == 1

    @pytest.mark.parametrize(
        "changes",
        [
            {"run-id": f"v9.9.9-{RUN_KEY}-a1"},
            {"run-id": "v1.4.0-ffffffffffff-a1"},
            {"run-id": f"v1.4.0-{RUN_KEY}-a2"},
            {"attempt": 2},
            {"run-key": "ffffffffffff"},
        ],
    )
    def test_a_run_id_that_disagrees_with_the_record_is_refused(self, changes: Dict[str, JsonValue]) -> None:
        with pytest.raises(SERunRecordRunIdMismatch):
            RunRecord.model_validate(a_data(**changes))

    def test_a_run_id_that_agrees_with_a_later_attempt_is_valid(self) -> None:
        record = RunRecord.model_validate(a_data(**{"run-id": f"v1.4.0-{RUN_KEY}-a3"}, attempt=3))
        assert record.attempt == 3

    def test_an_aborted_isolation_run_without_a_reason_is_refused(self) -> None:
        with pytest.raises(SERunRecordNoReason):
            RunRecord.model_validate(a_data(status="aborted-isolation"))

    @pytest.mark.parametrize("status", ["aborted-env", "completed", "running"])
    def test_a_reason_on_another_status_is_refused(self, status: str) -> None:
        with pytest.raises(SERunRecordInvalidReason):
            RunRecord.model_validate(a_data(status=status, reason="canary-found"))

    @pytest.mark.parametrize("reason", ["canary-found", "checksum-mismatch", "code-file"])
    def test_every_reason_is_valid_on_an_aborted_isolation_run(self, reason: str) -> None:
        assert RunRecord.model_validate(an_aborted_data(reason=reason)).reason is IncidentReason(reason)

    def test_an_aborted_env_run_may_hold_a_failure(self) -> None:
        record = RunRecord.model_validate(a_data(status="aborted-env", failure=" The container failed. "))
        assert record.failure == "The container failed."

    @pytest.mark.parametrize("status", ["running", "completed", "aborted-isolation"])
    def test_a_failure_on_another_status_is_refused(self, status: str) -> None:
        data = a_data(status=status, failure="It failed.")
        if status == "aborted-isolation":
            data["reason"] = "code-file"
        with pytest.raises(SERunRecordInvalidFailure):
            RunRecord.model_validate(data)

    def test_an_aborted_isolation_run_may_name_no_file(self) -> None:
        record = RunRecord.model_validate(an_aborted_data(reason="canary-found", **{"incident-file": None}))
        assert record.incident_file is None

    @pytest.mark.parametrize("exception", sorted(set(EXCEPTIONS.values()), key=str))
    def test_each_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidRunRecordException)
        assert issubclass(SEInvalidRunRecordException, SEInvalidModelException)

    @pytest.mark.parametrize("exception", [SERunRecordNoReason, SERunRecordRunIdMismatch])
    def test_the_rule_exceptions_derive_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidRunRecordException)

    def test_an_exception_exposes_its_cause_and_action(self) -> None:
        with pytest.raises(SERunRecordNoReason) as caught:
            RunRecord.model_validate(a_data(status="aborted-isolation"))
        assert caught.value.cause
        assert caught.value.action

    @pytest.mark.parametrize("data", [a_data(), an_aborted_data(degraded=True)])
    def test_round_trip(self, data: Dict[str, JsonValue]) -> None:
        record = RunRecord.model_validate(data)
        dumped = record.model_dump(by_alias=True)
        assert {"run-id", "run-key", "run-input", "incident-file"} <= set(dumped)
        assert RunRecord.model_validate(dumped) == record
        assert RunRecord.model_validate_json(record.model_dump_json(by_alias=True)) == record
