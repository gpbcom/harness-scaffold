from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.lack.exception import (
    SELackInvalidCapability,
    SELackInvalidMessage,
    SELackInvalidReplacement,
)


class Lack(BaseModel):
    """What an AI tool lacks, what replaces it and what the person is told.

    Attributes:
        capability (AdapterCapability): The capability the tool lacks.
        replacement (str): What replaces the capability.
        message (str): The message for the person.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    capability: AdapterCapability = Field(description="The capability the tool lacks.")
    replacement: str = Field(description="What replaces the capability.")
    message: str = Field(description="The message for the person.")

    @field_validator("capability", mode="before")
    def validate_capability(cls, value: JsonValue) -> AdapterCapability:
        """Check that the capability is an ``AdapterCapability`` or its string value.

        Args:
            value (JsonValue): The raw capability.

        Returns:
            AdapterCapability: The capability.

        Raises:
            SELackInvalidCapability: If the value is not a capability.
        """
        if isinstance(value, AdapterCapability):
            return value
        if isinstance(value, str) and value in {capability.value for capability in AdapterCapability}:
            return AdapterCapability(value)
        raise SELackInvalidCapability(
            f"Invalid capability: {value!r}.",
            f"Must be one of {', '.join(capability.value for capability in AdapterCapability)}.",
        )

    @field_validator("replacement", mode="before")
    def validate_replacement(cls, value: JsonValue) -> str:
        """Check that the replacement is a non-empty string.

        Args:
            value (JsonValue): The raw replacement.

        Returns:
            str: The stripped replacement.

        Raises:
            SELackInvalidReplacement: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SELackInvalidReplacement(
                f"Invalid replacement: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("message", mode="before")
    def validate_message(cls, value: JsonValue) -> str:
        """Check that the message is a non-empty string.

        Args:
            value (JsonValue): The raw message.

        Returns:
            str: The stripped message.

        Raises:
            SELackInvalidMessage: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SELackInvalidMessage(
                f"Invalid message: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()
