from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator, model_validator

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
    """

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

    @model_validator(mode="after")
    def validate_status_and_reason(self) -> DoneVerdict:  # noqa: N804
        """Check that the exit code agrees with the status and that a not-applicable verdict has its reason.

        Returns:
            DoneVerdict: The model, unchanged.

        Raises:
            SEDoneVerdictStatusMismatch: If the exit code contradicts the status.
            SEDoneVerdictReasonMissing: If a not-applicable verdict has no reason.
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
        return self
