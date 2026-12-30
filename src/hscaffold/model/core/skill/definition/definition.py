from __future__ import annotations

# Standard library imports
from re import fullmatch, split
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.skill.definition.exception import (
    SESkillDefinitionInvalidBody,
    SESkillDefinitionInvalidDescription,
    SESkillDefinitionInvalidName,
    SESkillDefinitionInvalidSideEffects,
)


class SkillDefinition(BaseModel):
    """A skill of the neutral agent pack, before an adapter renders it for its AI tool (REQ-T05-15).

    Attributes:
        NAME_PATTERN (ClassVar[str]): What a name matches, kebab-case.
        USE_WHEN (ClassVar[str]): The words that start the sentence saying when to use the skill.
        DESCRIPTION_MAX (ClassVar[int]): The longest description, in characters.
        name (str): The name of the skill.
        description (str): What the skill does, then when to use it.
        side_effects (bool): Whether the skill has side effects outside the working copy, keyed ``side-effects``.
        body (str): The instructions of the skill.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    NAME_PATTERN: ClassVar[str] = r"^[a-z][a-z0-9]*(-[a-z0-9]+)*$"
    USE_WHEN: ClassVar[str] = "Use when"
    DESCRIPTION_MAX: ClassVar[int] = 1536

    name: str = Field(description="The name of the skill.")
    description: str = Field(description="What the skill does, then when to use it.")
    side_effects: bool = Field(
        default=False, description="Whether the skill has side effects outside the working copy."
    )
    body: str = Field(description="The instructions of the skill.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check the name.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The stripped name.

        Raises:
            SESkillDefinitionInvalidName: If it is not a kebab-case string.
        """
        if isinstance(value, str) and fullmatch(cls.NAME_PATTERN, value.strip()):
            return value.strip()
        raise SESkillDefinitionInvalidName(
            f"Invalid name: {value!r}.",
            "Must be a kebab-case name, such as ticket-plan.",
        )

    @field_validator("description", mode="before")
    def validate_description(cls, value: JsonValue) -> str:
        """Check that the description says what the skill does, then when to use it.

        Args:
            value (JsonValue): The raw description.

        Returns:
            str: The stripped description.

        Raises:
            SESkillDefinitionInvalidDescription: If it is not a string of at most ``DESCRIPTION_MAX`` characters with
                a sentence starting with ``USE_WHEN`` after its first one.
        """
        if isinstance(value, str):
            text = value.strip()
            later = split(r"(?<=[.!?])\s+", text)[1:]
            if len(text) <= cls.DESCRIPTION_MAX and any(line.startswith(f"{cls.USE_WHEN} ") for line in later):
                return text
        raise SESkillDefinitionInvalidDescription(
            f"Invalid description: {value!r}.",
            f"Must say what the skill does, then hold a sentence starting with {cls.USE_WHEN}, "
            f"in at most {cls.DESCRIPTION_MAX} characters.",
        )

    @field_validator("side_effects", mode="before")
    def validate_side_effects(cls, value: JsonValue) -> bool:
        """Check whether the skill has side effects.

        Args:
            value (JsonValue): The raw flag, or None.

        Returns:
            bool: The flag, ``False`` for None.

        Raises:
            SESkillDefinitionInvalidSideEffects: If it is not a boolean.
        """
        if value is None:
            return False
        if isinstance(value, bool):
            return value
        raise SESkillDefinitionInvalidSideEffects(
            f"Invalid side-effects: {value!r}.",
            "Must be true or false.",
        )

    @field_validator("body", mode="before")
    def validate_body(cls, value: JsonValue) -> str:
        """Check the instructions.

        Args:
            value (JsonValue): The raw body.

        Returns:
            str: The body, as written.

        Raises:
            SESkillDefinitionInvalidBody: If it is not a non-empty string.
        """
        if isinstance(value, str) and value.strip():
            return value
        raise SESkillDefinitionInvalidBody(
            f"Invalid body: {value!r}.",
            "Must be the instructions of the skill.",
        )
