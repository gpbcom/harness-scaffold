from __future__ import annotations

# Standard library imports
import re

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.rule.draft.example.exception import (
    SERuleDraftExampleInvalidName,
    SERuleDraftExampleInvalidText,
)


class RuleDraftExample(BaseModel):
    """One example file of a drafted rule.

    Attributes:
        name (str): The file's relative path, with forward slashes.
        text (str): The file's text, kept exactly as given.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    name: str = Field(default="", description="The file's relative path.")
    text: str = Field(default="", description="The file's text.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that ``name`` is a relative path, strip it and turn backslashes into slashes.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The normalised path.

        Raises:
            SERuleDraftExampleInvalidName: If the value is no string or is no clean relative path.
        """
        if not isinstance(value, str):
            raise SERuleDraftExampleInvalidName(f"Invalid name: {value!r}.", "Must be a string.")
        name = value.strip().replace("\\", "/")
        segments = name.split("/")
        if not name or re.match(r"^[A-Za-z]:", name) is not None or any(part in ("", ".", "..") for part in segments):
            raise SERuleDraftExampleInvalidName(f"Invalid name: {value!r}.", "Must be a clean relative path.")
        return name

    @field_validator("text", mode="before")
    def validate_text(cls, value: JsonValue) -> str:
        """Check that ``text`` is a string that is not blank, and keep it as given.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The text, unchanged.

        Raises:
            SERuleDraftExampleInvalidText: If the value is no string or is blank.
        """
        if not isinstance(value, str) or not value.strip():
            raise SERuleDraftExampleInvalidText(f"Invalid text: {value!r}.", "Must be a text that is not blank.")
        return value
