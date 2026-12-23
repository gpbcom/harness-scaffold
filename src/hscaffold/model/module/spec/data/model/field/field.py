from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.spec.data.model.field.exception import (
    SEDataFieldInvalidName,
    SEDataFieldInvalidRequired,
    SEDataFieldInvalidRule,
    SEDataFieldInvalidType,
)


class DataField(BaseModel):
    """One field of an entity of the drafted data model.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        name (str): The name of the field.
        type (str): The type of the field.
        required (bool): Whether the field must hold a value.
        rule (Optional[str]): The rule the value follows.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    name: str = Field(description="The name of the field.")
    type: str = Field(description="The type of the field.")
    required: bool = Field(default=True, description="Whether the field must hold a value.")
    rule: Optional[str] = Field(default=None, description="The rule the value follows.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that ``name`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEDataFieldInvalidName: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEDataFieldInvalidName(f"Invalid name: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("type", mode="before")
    def validate_type(cls, value: JsonValue) -> str:
        """Check that ``type`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEDataFieldInvalidType: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEDataFieldInvalidType(f"Invalid type: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("required", mode="before")
    def validate_required(cls, value: JsonValue) -> bool:
        """Check that ``required`` is a bool, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag.

        Raises:
            SEDataFieldInvalidRequired: If the value is no bool.
        """
        if value is None:
            return True
        if not isinstance(value, bool):
            raise SEDataFieldInvalidRequired(f"Invalid required: {value!r}.", "Must be a bool.")
        return value

    @field_validator("rule", mode="before")
    def validate_rule(cls, value: JsonValue) -> Optional[str]:
        """Check that ``rule`` is a non-empty string, strip it, and keep ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEDataFieldInvalidRule: If the value is no string or is empty.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEDataFieldInvalidRule(f"Invalid rule: {value!r}.", "Must be a non-empty string, or None.")
        return text
