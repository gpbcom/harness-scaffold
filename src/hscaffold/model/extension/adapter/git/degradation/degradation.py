from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.git.degradation.exception import (
    SEDegradationInvalidInstead,
    SEDegradationInvalidOff,
    SEDegradationInvalidOperation,
    SEDegradationInvalidReason,
)


class Degradation(BaseModel):
    """What a Git host could not do, why, and what a person does instead.

    Attributes:
        operation (str): The operation the host could not do.
        reason (str): Why the host could not do it.
        instead (str): What a person does instead.
        off (bool): Whether this is plain Git's Off.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    operation: str = Field(description="The operation the host could not do.")
    reason: str = Field(description="Why the host could not do it.")
    instead: str = Field(description="What a person does instead.")
    off: bool = Field(default=False, description="Whether this is plain Git's Off.")

    @field_validator("operation", mode="before")
    def validate_operation(cls, value: JsonValue) -> str:
        """Check that the operation is a non-empty string.

        Args:
            value (JsonValue): The raw operation.

        Returns:
            str: The stripped operation.

        Raises:
            SEDegradationInvalidOperation: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEDegradationInvalidOperation(
                f"Invalid operation: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("reason", mode="before")
    def validate_reason(cls, value: JsonValue) -> str:
        """Check that the reason is a non-empty string.

        Args:
            value (JsonValue): The raw reason.

        Returns:
            str: The stripped reason.

        Raises:
            SEDegradationInvalidReason: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEDegradationInvalidReason(
                f"Invalid reason: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("instead", mode="before")
    def validate_instead(cls, value: JsonValue) -> str:
        """Check that the instead is a non-empty string.

        Args:
            value (JsonValue): The raw instead.

        Returns:
            str: The stripped instead.

        Raises:
            SEDegradationInvalidInstead: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEDegradationInvalidInstead(
                f"Invalid instead: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("off", mode="before")
    def validate_off(cls, value: JsonValue) -> bool:
        """Check that the off is a boolean.

        Args:
            value (JsonValue): The raw off.

        Returns:
            bool: The off, or ``False`` for ``None``.

        Raises:
            SEDegradationInvalidOff: If the value is not a boolean.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SEDegradationInvalidOff(
                f"Invalid off: {value!r}.",
                "Must be true or false.",
            )
        return value
