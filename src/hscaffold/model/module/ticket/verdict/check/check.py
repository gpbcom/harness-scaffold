from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator, model_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.done.failure.failure import DoneFailure
from hscaffold.model.module.ticket.verdict.check.exception import (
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


class VerdictCheck(BaseModel):
    """One check of the done check as the verdict file holds it (REQ-T06-12).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        name (str): The name of the check.
        command (List[str]): The command the engine ran, one item per argument.
        exit_code (Optional[int]): The exit code of the command.
        status (CheckStatus): The status of the check.
        output (Optional[str]): The relative POSIX path of the full output of the check.
        reason (str): Why the check failed, timed out or was skipped.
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
    command: List[str] = Field(default=[], description="The command the engine ran.")
    exit_code: Optional[int] = Field(default=None, description="The exit code of the command.")
    status: CheckStatus = Field(description="The status of the check.")
    output: Optional[str] = Field(default=None, description="The relative POSIX path of the full output.")
    reason: str = Field(default="", description="Why the check failed, timed out or was skipped.")
    failures: List[DoneFailure] = Field(default=[], description="The failures found.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that ``name`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEVerdictCheckInvalidName: If the value is no non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEVerdictCheckInvalidName(f"Invalid name: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("command", mode="before")
    def validate_command(cls, value: Optional[JsonValue]) -> List[str]:
        """Check that ``command`` is a list of strings, and turn ``None`` into ``[]``.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            List[str]: The command.

        Raises:
            SEVerdictCheckInvalidCommand: If the value is no list of strings.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
            raise SEVerdictCheckInvalidCommand(f"Invalid command: {value!r}.", "Must be a list of strings.")
        return [str(item) for item in value]

    @field_validator("exit_code", mode="before")
    def validate_exit_code(cls, value: Optional[JsonValue]) -> Optional[int]:
        """Check that ``exit_code`` is an integer, never a boolean, and keep ``None``.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            Optional[int]: The exit code, or ``None``.

        Raises:
            SEVerdictCheckInvalidExitCode: If the value is no integer.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int):
            raise SEVerdictCheckInvalidExitCode(f"Invalid exit_code: {value!r}.", "Must be an integer.")
        return value

    @field_validator("status", mode="before")
    def validate_status(cls, value: JsonValue) -> CheckStatus:
        """Check that ``status`` is a ``CheckStatus`` or its exact value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            CheckStatus: The status.

        Raises:
            SEVerdictCheckInvalidStatus: If the value is neither.
        """
        if isinstance(value, CheckStatus):
            return value
        if isinstance(value, str) and value in {member.value for member in CheckStatus}:
            return CheckStatus(value)
        raise SEVerdictCheckInvalidStatus(
            f"Invalid status: {value!r}.",
            "Must be one of " + ", ".join(member.value for member in CheckStatus) + ".",
        )

    @field_validator("output", mode="before")
    def validate_output(cls, value: Optional[JsonValue]) -> Optional[str]:
        """Check that ``output`` is a relative POSIX path, strip it, and keep ``None``.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            Optional[str]: The stripped path, or ``None``.

        Raises:
            SEVerdictCheckInvalidOutput: If the value is no relative POSIX path.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEVerdictCheckInvalidOutput(f"Invalid output: {value!r}.", "Must be a non-empty string.")
        path = value.strip()
        if path.startswith("/") or "\\" in path or ".." in path.split("/"):
            raise SEVerdictCheckInvalidOutput(
                f"Invalid output: {value!r}.",
                "Must be a relative POSIX path without a '..' segment.",
            )
        return path

    @field_validator("reason", mode="before")
    def validate_reason(cls, value: Optional[JsonValue]) -> str:
        """Check that ``reason`` is a string, strip it, and turn ``None`` into the default.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            str: The stripped reason.

        Raises:
            SEVerdictCheckInvalidReason: If the value is no string.
        """
        if value is None:
            return ""
        if not isinstance(value, str):
            raise SEVerdictCheckInvalidReason(f"Invalid reason: {value!r}.", "Must be a string.")
        return value.strip()

    @field_validator("failures", mode="before")
    def validate_failures(cls, value: Optional[JsonValue]) -> List[DoneFailure]:
        """Check that ``failures`` is a list of failures, and turn ``None`` into ``[]``.

        Args:
            value (Optional[JsonValue]): The raw input, each item a ``DoneFailure`` or a dictionary that is one.

        Returns:
            List[DoneFailure]: The failures.

        Raises:
            SEVerdictCheckInvalidFailures: If the value is no list of failures.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEVerdictCheckInvalidFailures(f"Invalid failures: {value!r}.", "Must be a list of failures.")
        failures: List[DoneFailure] = []
        for position, item in enumerate(value, start=1):
            if isinstance(item, DoneFailure):
                failures.append(item)
                continue
            if not isinstance(item, dict):
                raise SEVerdictCheckInvalidFailures(
                    f"Invalid failures: item {position} is {item!r}.",
                    "Each failure must be a dictionary of the failure's keys.",
                )
            try:
                failures.append(DoneFailure.model_validate(item))
            except ValidationError as error:
                raise SEVerdictCheckInvalidFailures(
                    f"Invalid failures: item {position} is refused.",
                    "Fix that failure's fields.",
                ) from error
            except SEInvalidModelException as error:
                raise SEVerdictCheckInvalidFailures(
                    f"Invalid failures: item {position} is refused. {error.cause}",
                    "Fix that failure's field.",
                ) from error
        return failures

    @model_validator(mode="after")
    def validate_status_and_exit_code(self) -> VerdictCheck:  # noqa: N804
        """Check that a passed check has no exit code other than 0.

        Returns:
            VerdictCheck: The model, unchanged.

        Raises:
            SEVerdictCheckStatusMismatch: If a passed check has a non-zero exit code.
        """
        if self.status is CheckStatus.PASSED and self.exit_code not in (None, 0):
            raise SEVerdictCheckStatusMismatch(
                f"Invalid status: {self.status.value!r} with exit_code {self.exit_code!r}.",
                "A passed check has no exit code or 0.",
            )
        return self

    @property
    def failing(self) -> bool:
        """Tell whether the check failed or timed out, which a pass never is.

        Returns:
            bool: ``True`` when the status is failed or timed-out.
        """
        return self.status in (CheckStatus.FAILED, CheckStatus.TIMED_OUT)
