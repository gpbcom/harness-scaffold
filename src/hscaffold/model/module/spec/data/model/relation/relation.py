from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.spec.data.model.relation.exception import (
    SEDataRelationInvalidDescription,
    SEDataRelationInvalidTarget,
)


class DataRelation(BaseModel):
    """One relation of an entity to another entity.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        target (str): The name of the entity it refers to.
        description (Optional[str]): What the relation means.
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

    target: str = Field(description="The name of the entity it refers to.")
    description: Optional[str] = Field(default=None, description="What the relation means.")

    @field_validator("target", mode="before")
    def validate_target(cls, value: JsonValue) -> str:
        """Check that ``target`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEDataRelationInvalidTarget: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEDataRelationInvalidTarget(f"Invalid target: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("description", mode="before")
    def validate_description(cls, value: JsonValue) -> Optional[str]:
        """Check that ``description`` is a non-empty string, strip it, and keep ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEDataRelationInvalidDescription: If the value is no string or is empty.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEDataRelationInvalidDescription(
                f"Invalid description: {value!r}.", "Must be a non-empty string, or None."
            )
        return text
