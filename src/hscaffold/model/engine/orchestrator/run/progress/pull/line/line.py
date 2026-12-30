from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.orchestrator.run.progress.pull.line.exception import (
    SEPullRequestLineInvalidBase,
    SEPullRequestLineInvalidConflicts,
    SEPullRequestLineInvalidCount,
    SEPullRequestLineInvalidNumber,
    SEPullRequestLineInvalidTicketId,
)


class PullRequestLine(BaseModel):
    """The counted checks of a ticket's pull request, and whether it conflicts.

    Attributes:
        NUMBER_MIN (ClassVar[int]): The lowest number a pull request has.
        ticket_id (str): The ticket of the pull request.
        number (int): The number of the pull request.
        base (str): The branch the pull request merges into.
        passed (int): How many checks passed.
        failed (int): How many checks failed.
        pending (int): How many checks have not ended.
        conflicts (bool): Whether the pull request conflicts with its base.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    NUMBER_MIN: ClassVar[int] = 1

    ticket_id: str = Field(description="The ticket of the pull request.")
    number: int = Field(description="The number of the pull request.")
    base: str = Field(description="The branch the pull request merges into.")
    passed: int = Field(default=0, description="How many checks passed.")
    failed: int = Field(default=0, description="How many checks failed.")
    pending: int = Field(default=0, description="How many checks have not ended.")
    conflicts: bool = Field(default=False, description="Whether the pull request conflicts with its base.")

    @field_validator("ticket_id", mode="before")
    def validate_ticket_id(cls, value: Optional[JsonValue]) -> str:
        """Check that the ticket id is a non-empty string.

        Args:
            value (Optional[JsonValue]): The raw ticket id.

        Returns:
            str: The stripped ticket id.

        Raises:
            SEPullRequestLineInvalidTicketId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEPullRequestLineInvalidTicketId(
                f"Invalid ticket_id: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("number", mode="before")
    def validate_number(cls, value: Optional[JsonValue]) -> int:
        """Check that the number is an integer of at least ``NUMBER_MIN``.

        Args:
            value (Optional[JsonValue]): The raw number.

        Returns:
            int: The number.

        Raises:
            SEPullRequestLineInvalidNumber: If the value is not such an integer.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.NUMBER_MIN:
            raise SEPullRequestLineInvalidNumber(
                f"Invalid number: {value!r}.",
                f"Must be an integer of at least {cls.NUMBER_MIN}.",
            )
        return value

    @field_validator("base", mode="before")
    def validate_base(cls, value: Optional[JsonValue]) -> str:
        """Check that the base is a non-empty string.

        Args:
            value (Optional[JsonValue]): The raw base.

        Returns:
            str: The stripped base.

        Raises:
            SEPullRequestLineInvalidBase: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEPullRequestLineInvalidBase(
                f"Invalid base: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("passed", "failed", "pending", mode="before")
    def validate_count(cls, value: Optional[JsonValue]) -> int:
        """Check that a count of checks is ``None`` or an integer of at least zero.

        Args:
            value (Optional[JsonValue]): The raw count.

        Returns:
            int: The count, ``0`` for ``None``.

        Raises:
            SEPullRequestLineInvalidCount: If the value is neither.
        """
        if value is None:
            return 0
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise SEPullRequestLineInvalidCount(
                f"Invalid count of checks: {value!r}.",
                "Must be an integer of at least 0.",
            )
        return value

    @field_validator("conflicts", mode="before")
    def validate_conflicts(cls, value: Optional[JsonValue]) -> bool:
        """Check that the conflicts flag is ``None`` or a boolean.

        Args:
            value (Optional[JsonValue]): The raw flag.

        Returns:
            bool: The flag, ``False`` for ``None``.

        Raises:
            SEPullRequestLineInvalidConflicts: If the value is neither.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SEPullRequestLineInvalidConflicts(
                f"Invalid conflicts: {value!r}.",
                "Must be a boolean.",
            )
        return value
