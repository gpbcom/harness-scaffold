from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.managed.layer.item.exception import (
    SEPackItemInvalidFields,
    SEPackItemInvalidKey,
    SEPackItemInvalidOrigin,
)


class PackItem(BaseModel):
    """One keyed item of a pack (a workflow step, an agent definition, a rule), as the layering works on it.

    Attributes:
        key (str): The step name, agent kind or rule ID of the item.
        fields (Dict[str, JsonValue]): The settings of the item.
        origin (str): The name of the pack that set the item.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    key: str = Field(description="The step name, agent kind or rule ID of the item.")
    fields: Dict[str, JsonValue] = Field(description="The settings of the item.")
    origin: str = Field(description="The name of the pack that set the item.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("key", mode="before")
    def validate_key(cls, value: JsonValue) -> str:
        """Check that ``key`` is a non-empty text and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped key.

        Raises:
            SEPackItemInvalidKey: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEPackItemInvalidKey(f"Invalid key: {value!r}.", "Must be a non-empty text.")
        return text

    @field_validator("fields", mode="before")
    def validate_fields(cls, value: JsonValue) -> Dict[str, JsonValue]:
        """Check that ``fields`` is a mapping with text keys.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Dict[str, JsonValue]: A copy of the mapping.

        Raises:
            SEPackItemInvalidFields: If the value is no mapping with text keys.
        """
        if not isinstance(value, dict) or not all(isinstance(name, str) for name in value):
            raise SEPackItemInvalidFields(f"Invalid fields: {value!r}.", "Must be a mapping with text keys.")
        return dict(value)

    @field_validator("origin", mode="before")
    def validate_origin(cls, value: JsonValue) -> str:
        """Check that ``origin`` is a non-empty text and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name of the pack.

        Raises:
            SEPackItemInvalidOrigin: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEPackItemInvalidOrigin(f"Invalid origin: {value!r}.", "Must be a non-empty text.")
        return text
