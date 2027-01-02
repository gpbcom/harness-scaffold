from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from typing import ClassVar, List, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator, model_validator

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
)


class DoneVerdict(BaseModel):
    """The verdict of one check of the done check: passed, failed or not applicable (UC-F5-05, REQ-T06-03).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        name (str): The name of the check.
        status (DoneStatus): The verdict.
        exit_code (Optional[int]): The exit code of the check's command, which decides the status.
        evidence (Optional[str]): The name of the evidence file in ``tests-evidences/``.
        reason (str): Why the check is not applicable.
        failures (List[DoneFailure]): The failures found.
        started (Optional[datetime]): When the check started, in UTC.
        ended (Optional[datetime]): When the check ended, in UTC, never before ``started``.
        duration_s (Optional[float]): How long the check ran, in seconds.
        slot_wait_s (float): How long the check waited for a heavy-work slot, in seconds.
        DURATION_S_MIN (ClassVar[float]): The shortest duration of a check.
        SLOT_WAIT_S_MIN (ClassVar[float]): The shortest wait for a heavy-work slot.
    """

    DURATION_S_MIN: ClassVar[float] = 0.0
    SLOT_WAIT_S_MIN: ClassVar[float] = 0.0

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    name: str = Field(description="The name of the check.")
    status: DoneStatus = Field(description="The verdict.")
    exit_code: Optional[int] = Field(default=None, description="The exit code of the check's command.")
    evidence: Optional[str] = Field(default=None, description="The name of the evidence file in tests-evidences.")
    reason: str = Field(default="", description="Why the check is not applicable.")
    failures: List[DoneFailure] = Field(default=[], description="The failures found.")
    started: Optional[datetime] = Field(default=None, description="When the check started.")
    ended: Optional[datetime] = Field(default=None, description="When the check ended.")
    duration_s: Optional[float] = Field(default=None, description="How long the check ran, in seconds.")
    slot_wait_s: float = Field(default=0.0, description="The wait for a heavy-work slot, in seconds.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that ``name`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEDoneVerdictInvalidName: If the value is no non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEDoneVerdictInvalidName(f"Invalid name: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("status", mode="before")
    def validate_status(cls, value: JsonValue) -> DoneStatus:
        """Check that ``status`` is a ``DoneStatus`` or its exact value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            DoneStatus: The status.

        Raises:
            SEDoneVerdictInvalidStatus: If the value is neither.
        """
        if isinstance(value, DoneStatus):
            return value
        if isinstance(value, str) and value in {member.value for member in DoneStatus}:
            return DoneStatus(value)
        raise SEDoneVerdictInvalidStatus(
            f"Invalid status: {value!r}.",
            "Must be one of " + ", ".join(member.value for member in DoneStatus) + ".",
        )

    @field_validator("exit_code", mode="before")
    def validate_exit_code(cls, value: Optional[JsonValue]) -> Optional[int]:
        """Check that ``exit_code`` is an integer, never a boolean, and keep ``None``.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            Optional[int]: The exit code, or ``None``.

        Raises:
            SEDoneVerdictInvalidExitCode: If the value is no integer.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int):
            raise SEDoneVerdictInvalidExitCode(f"Invalid exit_code: {value!r}.", "Must be an integer.")
        return value

    @field_validator("evidence", mode="before")
    def validate_evidence(cls, value: Optional[JsonValue]) -> Optional[str]:
        """Check that ``evidence`` is a non-empty string, strip it, and keep ``None``.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            Optional[str]: The stripped name, or ``None``.

        Raises:
            SEDoneVerdictInvalidEvidence: If the value is no non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEDoneVerdictInvalidEvidence(f"Invalid evidence: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("reason", mode="before")
    def validate_reason(cls, value: Optional[JsonValue]) -> str:
        """Check that ``reason`` is a string, strip it, and turn ``None`` into the default.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            str: The stripped reason.

        Raises:
            SEDoneVerdictInvalidReason: If the value is no string.
        """
        if value is None:
            return ""
        if not isinstance(value, str):
            raise SEDoneVerdictInvalidReason(f"Invalid reason: {value!r}.", "Must be a string.")
        return value.strip()

    @field_validator("failures", mode="before")
    def validate_failures(cls, value: Optional[JsonValue]) -> List[DoneFailure]:
        """Check that ``failures`` is a list of failures, and turn ``None`` into ``[]``.

        Args:
            value (Optional[JsonValue]): The raw input, each item a ``DoneFailure`` or a dictionary that is one.

        Returns:
            List[DoneFailure]: The failures.

        Raises:
            SEDoneVerdictInvalidFailures: If the value is no list of failures.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEDoneVerdictInvalidFailures(f"Invalid failures: {value!r}.", "Must be a list of failures.")
        failures: List[DoneFailure] = []
        for position, item in enumerate(value, start=1):
            if isinstance(item, DoneFailure):
                failures.append(item)
                continue
            if not isinstance(item, dict):
                raise SEDoneVerdictInvalidFailures(
                    f"Invalid failures: item {position} is {item!r}.",
                    "Each failure must be a dictionary of the failure's keys.",
                )
            try:
                failures.append(DoneFailure.model_validate(item))
            except ValidationError as error:
                raise SEDoneVerdictInvalidFailures(
                    f"Invalid failures: item {position} is refused.",
                    "Fix that failure's fields.",
                ) from error
            except SEInvalidModelException as error:
                raise SEDoneVerdictInvalidFailures(
                    f"Invalid failures: item {position} is refused. {error.cause}",
                    "Fix that failure's field.",
                ) from error
        return failures

    @field_validator("started", mode="before")
    def validate_started(cls, value: Union[JsonValue, datetime]) -> Optional[datetime]:
        """Check that ``started`` is a timezone-aware time, convert it to UTC, and keep ``None``.

        Args:
            value (Union[JsonValue, datetime]): The raw input.

        Returns:
            Optional[datetime]: The time in UTC, or ``None``.

        Raises:
            SEDoneVerdictInvalidStarted: If the value is no timezone-aware time.
        """
        if value is None:
            return None
        moment: Union[JsonValue, datetime] = value
        if isinstance(value, str):
            try:
                moment = datetime.fromisoformat(value.strip())
            except ValueError:
                moment = None
        if not isinstance(moment, datetime) or moment.utcoffset() is None:
            raise SEDoneVerdictInvalidStarted(f"Invalid started: {value!r}.", "Must be a timezone-aware ISO 8601 time.")
        return moment.astimezone(UTC)

    @field_validator("ended", mode="before")
    def validate_ended(cls, value: Union[JsonValue, datetime]) -> Optional[datetime]:
        """Check that ``ended`` is a timezone-aware time, convert it to UTC, and keep ``None``.

        Args:
            value (Union[JsonValue, datetime]): The raw input.

        Returns:
            Optional[datetime]: The time in UTC, or ``None``.

        Raises:
            SEDoneVerdictInvalidEnded: If the value is no timezone-aware time.
        """
        if value is None:
            return None
        moment: Union[JsonValue, datetime] = value
        if isinstance(value, str):
            try:
                moment = datetime.fromisoformat(value.strip())
            except ValueError:
                moment = None
        if not isinstance(moment, datetime) or moment.utcoffset() is None:
            raise SEDoneVerdictInvalidEnded(f"Invalid ended: {value!r}.", "Must be a timezone-aware ISO 8601 time.")
        return moment.astimezone(UTC)

    @field_validator("duration_s", mode="before")
    def validate_duration_s(cls, value: Optional[JsonValue]) -> Optional[float]:
        """Check that ``duration_s`` is a number of seconds, never a boolean, and keep ``None``.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            Optional[float]: The seconds, or ``None``.

        Raises:
            SEDoneVerdictInvalidDuration: If the value is no number of at least ``DURATION_S_MIN``.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not value >= cls.DURATION_S_MIN:
            raise SEDoneVerdictInvalidDuration(
                f"Invalid duration_s: {value!r}.", f"Must be a number >= {cls.DURATION_S_MIN}."
            )
        return float(value)

    @field_validator("slot_wait_s", mode="before")
    def validate_slot_wait_s(cls, value: Optional[JsonValue]) -> float:
        """Check that ``slot_wait_s`` is a number of seconds, never a boolean, and turn ``None`` into the default.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            float: The seconds.

        Raises:
            SEDoneVerdictInvalidSlotWait: If the value is no number of at least ``SLOT_WAIT_S_MIN``.
        """
        if value is None:
            return 0.0
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not value >= cls.SLOT_WAIT_S_MIN:
            raise SEDoneVerdictInvalidSlotWait(
                f"Invalid slot_wait_s: {value!r}.", f"Must be a number >= {cls.SLOT_WAIT_S_MIN}."
            )
        return float(value)

    @model_validator(mode="after")
    def validate_status_and_reason(self) -> DoneVerdict:  # noqa: N804
        """Check the exit code against the status, the reason of a not-applicable verdict and the order of the times.

        Returns:
            DoneVerdict: The model, unchanged.

        Raises:
            SEDoneVerdictStatusMismatch: If the exit code contradicts the status.
            SEDoneVerdictReasonMissing: If a not-applicable verdict has no reason.
            SEDoneVerdictEndedBeforeStarted: If ``ended`` is before ``started``.
        """
        if self.exit_code is not None:
            expected = DoneStatus.PASSED if self.exit_code == 0 else DoneStatus.FAILED
            if self.status is not expected:
                raise SEDoneVerdictStatusMismatch(
                    f"Invalid status: {self.status.value!r} with exit_code {self.exit_code!r}.",
                    f"Must be {expected.value!r}.",
                )
        if self.status is DoneStatus.NOT_APPLICABLE and not self.reason:
            raise SEDoneVerdictReasonMissing(
                "Invalid reason: empty.",
                "A not-applicable verdict must say why.",
            )
        if self.started is not None and self.ended is not None and self.ended < self.started:
            raise SEDoneVerdictEndedBeforeStarted(
                f"Invalid ended: {self.ended.isoformat()!r}.",
                f"Must not be before started {self.started.isoformat()!r}.",
            )
        return self
