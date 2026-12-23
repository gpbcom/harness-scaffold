from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator, model_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.verdict.check.check import VerdictCheck
from hscaffold.model.module.ticket.verdict.record.exception import (
    SEVerdictRecordInvalidChecks,
    SEVerdictRecordInvalidPassed,
    SEVerdictRecordInvalidTicket,
    SEVerdictRecordPassedMismatch,
)


class VerdictRecord(BaseModel):
    """The whole verdict of one done check, the content of ``verdict.json`` (REQ-T06-12).

    Attributes:
        TICKET_PATTERN (str): The pattern of a ticket ID.
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        ticket (str): The ID of the ticket.
        passed (bool): Whether the done check passed.
        checks (List[VerdictCheck]): The checks, at least one.
    """

    TICKET_PATTERN: ClassVar[str] = r"^T\d+\.\d{2}$"

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    ticket: str = Field(description="The ID of the ticket.")
    passed: bool = Field(description="Whether the done check passed.")
    checks: List[VerdictCheck] = Field(description="The checks, at least one.")

    @field_validator("ticket", mode="before")
    def validate_ticket(cls, value: JsonValue) -> str:
        """Check that ``ticket`` is a ticket ID and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped ticket ID.

        Raises:
            SEVerdictRecordInvalidTicket: If the value is no ticket ID.
        """
        if not isinstance(value, str) or not re.fullmatch(cls.TICKET_PATTERN, value.strip()):
            raise SEVerdictRecordInvalidTicket(
                f"Invalid ticket: {value!r}.",
                f"Must match {cls.TICKET_PATTERN}.",
            )
        return value.strip()

    @field_validator("passed", mode="before")
    def validate_passed(cls, value: JsonValue) -> bool:
        """Check that ``passed`` is a boolean.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The value.

        Raises:
            SEVerdictRecordInvalidPassed: If the value is no boolean.
        """
        if not isinstance(value, bool):
            raise SEVerdictRecordInvalidPassed(f"Invalid passed: {value!r}.", "Must be a boolean.")
        return value

    @field_validator("checks", mode="before")
    def validate_checks(cls, value: Optional[JsonValue]) -> List[VerdictCheck]:
        """Check that ``checks`` is a list of checks, at least one.

        Args:
            value (Optional[JsonValue]): The raw input, each item a ``VerdictCheck`` or a dictionary that is one.

        Returns:
            List[VerdictCheck]: The checks.

        Raises:
            SEVerdictRecordInvalidChecks: If the value is no list of checks.
        """
        if not isinstance(value, list) or not value:
            raise SEVerdictRecordInvalidChecks(
                f"Invalid checks: {value!r}.", "Must be a list of checks with at least one check."
            )
        checks: List[VerdictCheck] = []
        for position, item in enumerate(value, start=1):
            if isinstance(item, VerdictCheck):
                checks.append(item)
                continue
            if not isinstance(item, dict):
                raise SEVerdictRecordInvalidChecks(
                    f"Invalid checks: item {position} is {item!r}.",
                    "Each check must be a dictionary of the check's keys.",
                )
            try:
                checks.append(VerdictCheck.model_validate(item))
            except ValidationError as error:
                raise SEVerdictRecordInvalidChecks(
                    f"Invalid checks: item {position} is refused.",
                    "Fix that check's fields.",
                ) from error
            except SEInvalidModelException as error:
                raise SEVerdictRecordInvalidChecks(
                    f"Invalid checks: item {position} is refused. {error.cause}",
                    "Fix that check's field.",
                ) from error
        return checks

    @model_validator(mode="after")
    def validate_passed_and_checks(self) -> VerdictRecord:  # noqa: N804
        """Check that a passed verdict holds no failing check.

        Returns:
            VerdictRecord: The model, unchanged.

        Raises:
            SEVerdictRecordPassedMismatch: If a passed verdict holds a failing check.
        """
        if self.passed and self.failing:
            raise SEVerdictRecordPassedMismatch(
                f"Invalid passed: {self.passed!r} with failing checks {[check.name for check in self.failing]!r}.",
                "A verdict with a failed or timed-out check has not passed.",
            )
        return self

    @property
    def failing(self) -> List[VerdictCheck]:
        """List the failing checks, in order.

        Returns:
            List[VerdictCheck]: The failed and timed-out checks.
        """
        return [check for check in self.checks if check.failing]
