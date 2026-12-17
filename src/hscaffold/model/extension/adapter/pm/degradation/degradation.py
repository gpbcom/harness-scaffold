from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.degradation.exception import (
    SEDegradationInvalidAdapter,
    SEDegradationInvalidInstead,
    SEDegradationInvalidOperation,
    SEDegradationInvalidReason,
)
from hscaffold.model.extension.adapter.pm.model import PmModel


class Degradation(PmModel):
    """What an adapter returns for an operation its tool cannot do.

    Attributes:
        adapter (str): The adapter's ID.
        operation (str): The operation's name.
        reason (str): Why the tool cannot do the operation.
        instead (str): What a person does instead.
    """

    adapter: str = Field(description="The adapter's ID.")
    operation: str = Field(description="The operation's name.")
    reason: str = Field(description="Why the tool cannot do the operation.")
    instead: str = Field(description="What a person does instead.")

    @field_validator("adapter", mode="before")
    def validate_adapter(cls, value: JsonValue) -> str:
        """Check that the adapter is a non-empty string.

        Args:
            value (JsonValue): The raw adapter.

        Returns:
            str: The stripped adapter.

        Raises:
            SEDegradationInvalidAdapter: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEDegradationInvalidAdapter(
                f"Invalid adapter: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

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
