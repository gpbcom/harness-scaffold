from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.packaging.marketplace.skill.exception import (
    SEPluginSkillInvalidName,
    SEPluginSkillInvalidText,
)


class PluginSkill(BaseModel):
    """One skill a plugin ships.

    Attributes:
        KEBAB_CASE (ClassVar[re.Pattern[str]]): Pattern of a kebab-case word.
        model_config (ClassVar[ConfigDict]): Unknown keys are refused and the model cannot be changed.
        name (str): Name of the skill.
        text (str): Full text of its ``SKILL.md``.
    """

    KEBAB_CASE: ClassVar[re.Pattern[str]] = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
    model_config: ClassVar[ConfigDict] = ConfigDict(extra="forbid", frozen=True)

    name: str = Field(description="Name of the skill.")
    text: str = Field(description="Full text of the SKILL.md of the skill.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that the name is a kebab-case word.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The name, stripped.

        Raises:
            SEPluginSkillInvalidName: If the value is not a kebab-case word.
        """
        if isinstance(value, str):
            text = value.strip()
            if cls.KEBAB_CASE.fullmatch(text):
                return text
        raise SEPluginSkillInvalidName(
            f"Invalid name: {value!r}.",
            "Must be a kebab-case word, such as ticket-plan.",
        )

    @field_validator("text", mode="before")
    def validate_text(cls, value: JsonValue) -> str:
        """Check that the text is not blank.

        Args:
            value (JsonValue): The raw text.

        Returns:
            str: The text, as it is.

        Raises:
            SEPluginSkillInvalidText: If the value is not a non-blank string.
        """
        if isinstance(value, str) and value.strip():
            return value
        raise SEPluginSkillInvalidText(
            f"Invalid text: {value!r}.",
            "Must be a non-blank string.",
        )
