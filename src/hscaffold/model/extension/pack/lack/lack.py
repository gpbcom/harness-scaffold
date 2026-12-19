from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.pack.lack.exception import (
    SEPackLackInvalidCommand,
    SEPackLackInvalidMessage,
    SEPackLackInvalidPack,
    SEPackLackInvalidReplacement,
)


class PackLack(BaseModel):
    """What a pack lacks, the replacement it gives and the sentence that tells the person.

    Attributes:
        pack (str): The id of the pack.
        command (str): The name of the command the pack lacks, such as lint.
        replacement (str): What replaces the command.
        message (str): The sentence for the person.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    pack: str = Field(description="The id of the pack.")
    command: str = Field(description="The name of the command the pack lacks, such as lint.")
    replacement: str = Field(description="What replaces the command.")
    message: str = Field(description="The sentence for the person.")

    @field_validator("pack", mode="before")
    def validate_pack(cls, value: JsonValue) -> str:
        """Check that the pack is a non-empty string.

        Args:
            value (JsonValue): The raw pack.

        Returns:
            str: The stripped pack.

        Raises:
            SEPackLackInvalidPack: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEPackLackInvalidPack(
                "Invalid pack.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("command", mode="before")
    def validate_command(cls, value: JsonValue) -> str:
        """Check that the command is a non-empty string.

        Args:
            value (JsonValue): The raw command.

        Returns:
            str: The stripped command.

        Raises:
            SEPackLackInvalidCommand: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEPackLackInvalidCommand(
                "Invalid command.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("replacement", mode="before")
    def validate_replacement(cls, value: JsonValue) -> str:
        """Check that the replacement is a non-empty string.

        Args:
            value (JsonValue): The raw replacement.

        Returns:
            str: The stripped replacement.

        Raises:
            SEPackLackInvalidReplacement: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEPackLackInvalidReplacement(
                "Invalid replacement.",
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
            SEPackLackInvalidMessage: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEPackLackInvalidMessage(
                "Invalid message.",
                "Must be a non-empty string.",
            )
        return value.strip()
