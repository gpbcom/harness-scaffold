from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.ai.instruction.include.exception import (
    SEInstructionIncludeInvalidLine,
    SEInstructionIncludeInvalidTarget,
)


class InstructionInclude(BaseModel):
    """One include a tool understands (``@AGENT.md``), found in an instruction file.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38), by Python name too.
        LINE_MIN (ClassVar[int]): The first line number of a file.
        line (int): The line of the include.
        target (str): The included path as written, relative, absolute or starting with ``~``.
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

    LINE_MIN: ClassVar[int] = 1

    line: int = Field(description="The line of the include, 1 or more.")
    target: str = Field(description="The included path as written.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("line", mode="before")
    def validate_line(cls, value: JsonValue) -> int:
        """Check that ``line`` is an integer of ``LINE_MIN`` or more.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The line number.

        Raises:
            SEInstructionIncludeInvalidLine: If the value is no integer, is a bool or is below ``LINE_MIN``.
        """
        if isinstance(value, int) and not isinstance(value, bool) and value >= cls.LINE_MIN:
            return value
        raise SEInstructionIncludeInvalidLine(
            f"Invalid line: {value!r}.", f"Must be an integer of {cls.LINE_MIN} or more."
        )

    @field_validator("target", mode="before")
    def validate_target(cls, value: JsonValue) -> str:
        """Check that ``target`` is a non-empty text, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped target.

        Raises:
            SEInstructionIncludeInvalidTarget: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEInstructionIncludeInvalidTarget(f"Invalid target: {value!r}.", "Must be a non-empty string.")
        return value.strip()
