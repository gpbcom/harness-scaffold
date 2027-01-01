from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.entry.text.exception import (
    SETextEntryInvalidKey,
    SETextEntryInvalidValue,
)


class TextEntry(BaseModel):
    """One named text, where a model would otherwise hold a dictionary (D66).

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        key (str): The name of the entry, never empty.
        value (str): The text, kept as given.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    key: str = Field(description="The name of the entry.")
    value: str = Field(description="The text of the entry.")

    @field_validator("key", mode="before")
    def validate_key(cls, value: JsonValue) -> str:
        """Check that ``key`` is a non-empty string, kept as given.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The key, never stripped.

        Raises:
            SETextEntryInvalidKey: If the value is no string or is empty.
        """
        if isinstance(value, str) and value:
            return value
        raise SETextEntryInvalidKey(
            f"Invalid key: {value!r}.",  # noqa: E501
            "Must be a non-empty string.",
        )

    @field_validator("value", mode="before")
    def validate_value(cls, value: JsonValue) -> str:
        """Check that ``value`` is a string, the empty one included, kept as given.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The text.

        Raises:
            SETextEntryInvalidValue: If the value is no string.
        """
        if isinstance(value, str):
            return value
        raise SETextEntryInvalidValue(
            f"Invalid value: {value!r}.",  # noqa: E501
            "Must be a string.",
        )
