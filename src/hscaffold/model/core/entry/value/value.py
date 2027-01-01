from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.entry.value.exception import (
    SEJsonEntryInvalidKey,
)


class JsonEntry(BaseModel):
    """One named JSON value, where a model would otherwise hold a dictionary (D66).

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        key (str): The name of the entry, never empty.
        value (JsonValue): The value, kept as given.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    key: str = Field(description="The name of the entry.")
    value: JsonValue = Field(default=None, description="The JSON value of the entry.")

    @field_validator("key", mode="before")
    def validate_key(cls, value: JsonValue) -> str:
        """Check that ``key`` is a non-empty string, kept as given.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The key, never stripped.

        Raises:
            SEJsonEntryInvalidKey: If the value is no string or is empty.
        """
        if isinstance(value, str) and value:
            return value
        raise SEJsonEntryInvalidKey(
            f"Invalid key: {value!r}.",  # noqa: E501
            "Must be a non-empty string.",
        )

    @field_validator("value", mode="before")
    def validate_value(cls, value: JsonValue) -> JsonValue:
        """Keep ``value`` as given, ``None`` being its default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The same value.
        """
        return value
