from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Optional

# Third-party imports
from pydantic import Field, JsonValue, ValidationError, field_validator, model_validator

# First-party imports
from hscaffold.model.module.qa.model import QaModel
from hscaffold.model.module.qa.runner.enums import IncidentReason, RunStatus
from hscaffold.model.module.qa.runner.run.input.exception import SEInvalidRunInputException
from hscaffold.model.module.qa.runner.run.input.input import RunInput
from hscaffold.model.module.qa.runner.run.record.exception import (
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
from hscaffold.model.module.qa.verdict.model import VerdictModel


class RunRecord(QaModel):
    """The content of ``run.json``, the record of one run of the fleet.

    Attributes:
        RUN_KEY_PATTERN (ClassVar[str]): The pattern of a run key, 12 hexadecimal characters.
        ATTEMPT_MIN (ClassVar[int]): The number of the first attempt.
        run_id (str): The run ID, ``<release>-<run-key>-a<attempt>``.
        run_key (str): The run key, the hash of ``run_input``.
        run_input (RunInput): The inputs of the run.
        attempt (int): The number of the attempt.
        status (RunStatus): The status of the run.
        degraded (bool): True for a run without a test-environment contract.
        reason (Optional[IncidentReason]): Why the run aborted for isolation, only for that status.
        incident_file (Optional[str]): The relative path of the file the incident names.
        failure (Optional[str]): Why the run aborted for another cause than isolation, only for ``aborted-env``.
    """

    RUN_KEY_PATTERN: ClassVar[str] = r"^[0-9a-f]{12}$"
    ATTEMPT_MIN: ClassVar[int] = 1

    run_id: str = Field(description="The run ID, <release>-<run-key>-a<attempt>.")
    run_key: str = Field(description="The run key, the hash of the run input.")
    run_input: RunInput = Field(description="The inputs of the run.")
    attempt: int = Field(description="The number of the attempt.")
    status: RunStatus = Field(description="The status of the run.")
    degraded: bool = Field(description="True for a run without a test-environment contract.")
    reason: Optional[IncidentReason] = Field(default=None, description="Why the run aborted for isolation.")
    incident_file: Optional[str] = Field(default=None, description="The relative path the incident names.")
    failure: Optional[str] = Field(default=None, description="Why the run aborted for another cause than isolation.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("run_id", mode="before")
    def validate_run_id(cls, value: JsonValue) -> str:
        """Check that ``run-id`` is ``<release>-<run-key>-a<attempt>``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped run ID.

        Raises:
            SERunRecordInvalidRunId: If the value does not match ``RUN_ID_PATTERN``.
        """
        text = cls._matching(value, VerdictModel.RUN_ID_PATTERN)
        if text is None:
            raise SERunRecordInvalidRunId(f"Invalid run-id: {value!r}.", "Must be <release>-<run-key>-a<attempt>.")
        return text

    @field_validator("run_key", mode="before")
    def validate_run_key(cls, value: JsonValue) -> str:
        """Check that ``run-key`` is 12 lower-case hexadecimal characters.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped run key.

        Raises:
            SERunRecordInvalidRunKey: If the value does not match ``RUN_KEY_PATTERN``.
        """
        text = cls._matching(value, cls.RUN_KEY_PATTERN)
        if text is None:
            raise SERunRecordInvalidRunKey(
                f"Invalid run-key: {value!r}.", "Must be 12 lower-case hexadecimal characters."
            )
        return text

    @field_validator("run_input", mode="before")
    def validate_run_input(cls, value: JsonValue) -> RunInput:
        """Check that ``run-input`` is a valid run input.

        Args:
            value (JsonValue): The raw input.

        Returns:
            RunInput: The run input.

        Raises:
            SERunRecordInvalidRunInput: If the value is no mapping or run input, or is invalid.
        """
        if isinstance(value, RunInput):
            return value
        if isinstance(value, dict):
            try:
                return RunInput.model_validate(value)
            except (SEInvalidRunInputException, ValidationError) as error:
                raise SERunRecordInvalidRunInput(
                    f"Invalid run-input: {value!r}.",
                    "Must hold a valid release, build, spec-checksum, fleet-version and seed.",
                ) from error
        raise SERunRecordInvalidRunInput(
            f"Invalid run-input: {value!r}.", "Must hold a valid release, build, spec-checksum, fleet-version and seed."
        )

    @field_validator("attempt", mode="before")
    def validate_attempt(cls, value: JsonValue) -> int:
        """Check that ``attempt`` is an integer of at least ``ATTEMPT_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The attempt.

        Raises:
            SERunRecordInvalidAttempt: If the value is no integer, or is too small.
        """
        count = cls._count(value, cls.ATTEMPT_MIN)
        if count is None:
            raise SERunRecordInvalidAttempt(
                f"Invalid attempt: {value!r}.", f"Must be an integer of at least {cls.ATTEMPT_MIN}."
            )
        return count

    @field_validator("status", mode="before")
    def validate_status(cls, value: JsonValue) -> RunStatus:
        """Check that ``status`` is a run status.

        Args:
            value (JsonValue): The raw input.

        Returns:
            RunStatus: The status.

        Raises:
            SERunRecordInvalidStatus: If the value is no run status.
        """
        status = cls._member(value, RunStatus)
        if status is None:
            raise SERunRecordInvalidStatus(
                f"Invalid status: {value!r}.", "Must be aborted-env, aborted-isolation, completed or running."
            )
        return status

    @field_validator("degraded", mode="before")
    def validate_degraded(cls, value: JsonValue) -> bool:
        """Check that ``degraded`` is a boolean.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag.

        Raises:
            SERunRecordInvalidDegraded: If the value is not a bool.
        """
        if not isinstance(value, bool):
            raise SERunRecordInvalidDegraded(f"Invalid degraded: {value!r}.", "Must be true or false.")
        return value

    @field_validator("reason", mode="before")
    def validate_reason(cls, value: JsonValue) -> Optional[IncidentReason]:
        """Check that ``reason`` is an incident reason, and keep ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[IncidentReason]: The reason, or ``None``.

        Raises:
            SERunRecordInvalidReason: If the value is no incident reason.
        """
        if value is None:
            return None
        reason = cls._member(value, IncidentReason)
        if reason is None:
            raise SERunRecordInvalidReason(
                f"Invalid reason: {value!r}.", "Must be canary-found, checksum-mismatch or code-file."
            )
        return reason

    @field_validator("incident_file", mode="before")
    def validate_incident_file(cls, value: JsonValue) -> Optional[str]:
        """Check that ``incident-file`` is a relative POSIX path, and keep ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped path, or ``None``.

        Raises:
            SERunRecordInvalidIncidentFile: If the value is no relative path.
        """
        if value is None:
            return None
        path = cls._path(value)
        if path is None:
            raise SERunRecordInvalidIncidentFile(
                f"Invalid incident-file: {value!r}.", "Must be a relative path with forward slashes."
            )
        return path

    @field_validator("failure", mode="before")
    def validate_failure(cls, value: JsonValue) -> Optional[str]:
        """Check that ``failure`` is a non-empty sentence, and keep ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped failure, or ``None``.

        Raises:
            SERunRecordInvalidFailure: If the value is no non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SERunRecordInvalidFailure(f"Invalid failure: {value!r}.", "Must be a non-empty sentence.")
        return value.strip()

    @model_validator(mode="after")
    def check_record(self) -> RunRecord:  # noqa: N804
        """Check the run ID and the reason against the rest of the record.

        Returns:
            RunRecord: This model.

        Raises:
            SERunRecordRunIdMismatch: If ``run-id`` disagrees with the release, key or attempt.
            SERunRecordNoReason: If the run aborted for isolation with no reason.
            SERunRecordInvalidReason: If a reason is set on another status.
            SERunRecordInvalidFailure: If a failure is set on another status than ``aborted-env``.
        """
        found = re.fullmatch(VerdictModel.RUN_ID_PATTERN, self.run_id)
        if (
            found is None
            or found.group("release") != self.run_input.release
            or found.group("key") != self.run_key
            or int(found.group("attempt")) != self.attempt
        ):
            raise SERunRecordRunIdMismatch(
                f"Invalid run-id: {self.run_id!r}.", "Must be built from the release, run-key and attempt."
            )
        aborted = self.status is RunStatus.ABORTED_ISOLATION
        if aborted and self.reason is None:
            raise SERunRecordNoReason("Invalid reason: None.", "Must be set when status is aborted-isolation.")
        if not aborted and self.reason is not None:
            raise SERunRecordInvalidReason(
                f"Invalid reason: {self.reason.value!r}.", "Must be unset unless status is aborted-isolation."
            )
        if self.failure is not None and self.status is not RunStatus.ABORTED_ENV:
            raise SERunRecordInvalidFailure(
                f"Invalid failure: {self.failure!r}.", "Must be unset unless status is aborted-env."
            )
        return self
