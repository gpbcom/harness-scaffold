from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.entry.listing.exception import (
    SEListEntryInvalidKey,
    SEListEntryInvalidValues,
)


class ListEntry(BaseModel):
    """One named list of texts, where a model would otherwise hold a dictionary (D66).

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        key (str): The name of the entry, never empty.
        values (List[str]): The texts, in their order.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    key: str = Field(description="The name of the entry.")
    values: List[str] = Field(default=[], description="The texts listed under the name.")

    @field_validator("key", mode="before")
    def validate_key(cls, value: JsonValue) -> str:
        """Check that ``key`` is a non-empty string, kept as given.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The key, never stripped.

        Raises:
            SEListEntryInvalidKey: If the value is no string or is empty.
        """
        if isinstance(value, str) and value:
            return value
        raise SEListEntryInvalidKey(
            f"Invalid key: {value!r}.",  # noqa: E501
            "Must be a non-empty string.",
        )

    @field_validator("values", mode="before")
    def validate_values(cls, value: JsonValue) -> List[str]:
        """Check that ``values`` is a list or a tuple of strings, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The texts, in their order.

        Raises:
            SEListEntryInvalidValues: If the value is no list or tuple, or holds something else than a string.
        """
        if value is None:
            return []
        if isinstance(value, (list, tuple)):
            texts = [item for item in value if isinstance(item, str)]
            if len(texts) == len(value):
                return texts
        raise SEListEntryInvalidValues(
            f"Invalid values: {value!r}.",  # noqa: E501
            "Must be a list of strings.",
        )
