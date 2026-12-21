from __future__ import annotations

# Standard library imports
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationInfo, field_validator, model_validator

# First-party imports
from hscaffold.model.extension.adapter.ai.instruction.enums import InstructionKind
from hscaffold.model.extension.adapter.ai.instruction.exception import (
    SEToolInstructionInvalidEnforcers,
    SEToolInstructionInvalidKind,
    SEToolInstructionInvalidLineEnd,
    SEToolInstructionInvalidLineStart,
    SEToolInstructionInvalidPath,
    SEToolInstructionInvalidReadBy,
    SEToolInstructionInvalidText,
)
from hscaffold.model.extension.pack.relative.path.path import RelativePath


class ToolInstruction(BaseModel):
    """One instruction an AI coding tool adapter read in one file.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38), by Python name too.
        LINE_MIN (ClassVar[int]): The first line number of a file.
        path (str): The file's path relative to the project root, with ``/``.
        read_by (str): The id of the adapter that read it.
        kind (InstructionKind): Whether the instruction is a rule or context.
        line_start (int): The first line of the instruction.
        line_end (int): The last line of the instruction, at least ``line_start``.
        text (str): The text of the instruction.
        enforcers (List[str]): The enforcers the instruction names.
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

    path: str = Field(description="The relative path of the file with /.")
    read_by: str = Field(description="The id of the adapter that read the instruction.")
    kind: InstructionKind = Field(default=InstructionKind.RULE, description="Whether it is a rule or context.")
    line_start: int = Field(description="The first line of the instruction, 1 or more.")
    line_end: int = Field(description="The last line of the instruction, at least line-start.")
    text: str = Field(description="The text of the instruction.")
    enforcers: List[str] = Field(default_factory=list, description="The enforcers the instruction names.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` is a relative path with ``/``, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEToolInstructionInvalidPath: If the value is no string or no relative path.
        """
        if isinstance(value, str) and RelativePath().is_relative(value.strip(), allow_root=False):
            return value.strip()
        raise SEToolInstructionInvalidPath(
            f"Invalid path: {value!r}.", "Must be a relative path with / separators and no .. part."
        )

    @field_validator("read_by", mode="before")
    def validate_read_by(cls, value: JsonValue) -> str:
        """Check that ``read-by`` is a non-empty text, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEToolInstructionInvalidReadBy: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEToolInstructionInvalidReadBy(f"Invalid read-by: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> InstructionKind:
        """Check that ``kind`` is an instruction kind or its value, ``None`` becoming a rule.

        Args:
            value (JsonValue): The raw input.

        Returns:
            InstructionKind: The kind.

        Raises:
            SEToolInstructionInvalidKind: If the value is no instruction kind.
        """
        if value is None:
            return InstructionKind.RULE
        if isinstance(value, InstructionKind):
            return value
        allowed = [kind.value for kind in InstructionKind]
        if isinstance(value, str) and value.strip() in allowed:
            return InstructionKind(value.strip())
        raise SEToolInstructionInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("line_start", "line_end", mode="before")
    def validate_lines(cls, value: JsonValue, info: ValidationInfo) -> int:
        """Check that a line number is an integer of ``LINE_MIN`` or more.

        Args:
            value (JsonValue): The raw input.
            info (ValidationInfo): The field being validated.

        Returns:
            int: The line number.

        Raises:
            SEToolInstructionInvalidLineStart: If ``line-start`` is no integer of ``LINE_MIN`` or more.
            SEToolInstructionInvalidLineEnd: If ``line-end`` is no integer of ``LINE_MIN`` or more.
        """
        if isinstance(value, int) and not isinstance(value, bool) and value >= cls.LINE_MIN:
            return value
        exception = (
            SEToolInstructionInvalidLineStart if info.field_name == "line_start" else SEToolInstructionInvalidLineEnd
        )
        name = "line-start" if info.field_name == "line_start" else "line-end"
        raise exception(f"Invalid {name}: {value!r}.", f"Must be an integer of {cls.LINE_MIN} or more.")

    @field_validator("text", mode="before")
    def validate_text(cls, value: JsonValue) -> str:
        """Check that ``text`` is a non-empty text, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEToolInstructionInvalidText: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEToolInstructionInvalidText(f"Invalid text: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("enforcers", mode="before")
    def validate_enforcers(cls, value: JsonValue) -> List[str]:
        """Check that ``enforcers`` is a list of non-empty texts, ``None`` becoming an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped enforcers.

        Raises:
            SEToolInstructionInvalidEnforcers: If the value is no list or tuple of non-empty strings.
        """
        if value is None:
            return []
        if isinstance(value, (list, tuple)) and all(isinstance(item, str) and item.strip() for item in value):
            return [str(item).strip() for item in value]
        raise SEToolInstructionInvalidEnforcers(
            f"Invalid enforcers: {value!r}.", "Must be a list of non-empty strings."
        )

    @model_validator(mode="after")
    def validate_instruction(self) -> ToolInstruction:  # noqa: N804
        """Check the order of the lines.

        Returns:
            ToolInstruction: The instruction, unchanged.

        Raises:
            SEToolInstructionInvalidLineEnd: If ``line-end`` comes before ``line-start``.
        """
        if self.line_end < self.line_start:
            raise SEToolInstructionInvalidLineEnd(
                f"Invalid line-end: {self.line_end!r}.", f"Must be at least line-start, {self.line_start}."
            )
        return self
