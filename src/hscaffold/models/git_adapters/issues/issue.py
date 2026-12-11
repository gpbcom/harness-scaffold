from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.models.git_adapters.issues.exceptions import (
    SEGitIssueInvalidAddress,
    SEGitIssueInvalidNumber,
)


class GitIssue(BaseModel):
    """One issue created on a Git host.

    Attributes:
        NUMBER_MIN (int): The least issue number.
        number (int): The number of the issue on the host.
        address (str): The address of the issue.
    """

    NUMBER_MIN: ClassVar[int] = 1

    model_config = ConfigDict(extra="forbid", frozen=True)

    number: int = Field(description="The number of the issue on the host.")
    address: str = Field(description="The address of the issue.")

    @field_validator("number", mode="before")
    def validate_number(cls, value: JsonValue) -> int:
        """Check that the number is an integer of at least the minimum.

        Args:
            value (JsonValue): The raw number.

        Returns:
            int: The number.

        Raises:
            SEGitIssueInvalidNumber: If the value is not an integer of at least ``NUMBER_MIN``.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.NUMBER_MIN:
            raise SEGitIssueInvalidNumber(
                f"Invalid number: {value!r}.",
                f"Must be an integer of at least {cls.NUMBER_MIN}.",
            )
        return value

    @field_validator("address", mode="before")
    def validate_address(cls, value: JsonValue) -> str:
        """Check that the address is a non-empty string.

        Args:
            value (JsonValue): The raw address.

        Returns:
            str: The stripped address.

        Raises:
            SEGitIssueInvalidAddress: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEGitIssueInvalidAddress(
                f"Invalid address: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()
