from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.rule.efficiency.enums import EfficiencySection
from hscaffold.model.module.rule.efficiency.finding.exception import (
    SEEfficiencyFindingInvalidLine,
    SEEfficiencyFindingInvalidMessage,
    SEEfficiencyFindingInvalidSection,
    SEEfficiencyFindingInvalidSubject,
)


class EfficiencyFinding(BaseModel):
    """One gap that the check of an efficiency report finds.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        section (Optional[EfficiencySection]): The section concerned, ``None`` meaning the report as a whole.
        line (int): The 1-based line concerned, 0 meaning no line.
        subject (str): The figure, lever, heading or placeholder named.
        message (str): What is wrong.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=False,
        serialize_by_alias=True,
    )

    section: Optional[EfficiencySection] = Field(
        default=None, description="The section concerned, None meaning the report as a whole."
    )
    line: int = Field(default=0, description="The 1-based line concerned, 0 meaning no line.")
    subject: str = Field(description="The figure, lever, heading or placeholder named.")
    message: str = Field(description="What is wrong.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("section", mode="before")
    def validate_section(cls, value: JsonValue) -> Optional[EfficiencySection]:
        """Check that ``section`` is a section or its value, ``None`` staying ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[EfficiencySection]: The section.

        Raises:
            SEEfficiencyFindingInvalidSection: If the value is no section.
        """
        if value is None or isinstance(value, EfficiencySection):
            return value
        allowed = [section.value for section in EfficiencySection]
        if isinstance(value, str) and value in allowed:
            return EfficiencySection(value)
        raise SEEfficiencyFindingInvalidSection(f"Invalid section: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("line", mode="before")
    def validate_line(cls, value: JsonValue) -> int:
        """Check that ``line`` is a non-negative integer, ``None`` giving 0.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The line number.

        Raises:
            SEEfficiencyFindingInvalidLine: If the value is a boolean, no integer or negative.
        """
        if value is None:
            return 0
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise SEEfficiencyFindingInvalidLine(f"Invalid line: {value!r}.", "Must be an integer of at least 0.")
        return value

    @field_validator("subject", mode="before")
    def validate_subject(cls, value: JsonValue) -> str:
        """Check that ``subject`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped subject.

        Raises:
            SEEfficiencyFindingInvalidSubject: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEEfficiencyFindingInvalidSubject(f"Invalid subject: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("message", mode="before")
    def validate_message(cls, value: JsonValue) -> str:
        """Check that ``message`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped message.

        Raises:
            SEEfficiencyFindingInvalidMessage: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEEfficiencyFindingInvalidMessage(f"Invalid message: {value!r}.", "Must be a non-empty string.")
        return text
