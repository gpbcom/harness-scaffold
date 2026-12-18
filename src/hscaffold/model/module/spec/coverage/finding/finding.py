from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, Optional, Type

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationInfo, field_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.pack.enums import CodeItemKind
from hscaffold.model.module.spec.coverage.enums import SpecCoverageState
from hscaffold.model.module.spec.coverage.finding.exception import (
    SESpecCoverageFindingInvalidFile,
    SESpecCoverageFindingInvalidItem,
    SESpecCoverageFindingInvalidKind,
    SESpecCoverageFindingInvalidLine,
    SESpecCoverageFindingInvalidReason,
    SESpecCoverageFindingInvalidState,
)


class SpecCoverageFinding(BaseModel):
    """One problem found in the coverage file.

    Attributes:
        LINE_MIN (ClassVar[int]): The smallest line number.
        PATH_SEPARATOR (ClassVar[str]): The separator of the segments of a path.
        DRIVE_PATTERN (ClassVar[str]): The pattern of a path that starts with a drive letter and a colon.
        TEXT_EXCEPTIONS (ClassVar[Dict[str, Type[SEInvalidModelException]]]): The exception of each text field.
        file (str): The coverage file, relative, with ``/``.
        line (int): The line of the coverage file, from ``LINE_MIN``.
        state (SpecCoverageState): The state of the row.
        kind (CodeItemKind): The kind of the item.
        item (str): The name of the item.
        reason (str): Why the row is in that state.
    """

    LINE_MIN: ClassVar[int] = 1
    PATH_SEPARATOR: ClassVar[str] = "/"
    DRIVE_PATTERN: ClassVar[str] = r"^[A-Za-z]:"
    TEXT_EXCEPTIONS: ClassVar[Dict[str, Type[SEInvalidModelException]]] = {
        "item": SESpecCoverageFindingInvalidItem,
        "reason": SESpecCoverageFindingInvalidReason,
    }

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, validate_default=True)

    file: str = Field(description="The coverage file.")
    line: int = Field(default=1, description="The line of the coverage file.")
    state: SpecCoverageState = Field(description="The state of the row.")
    kind: CodeItemKind = Field(description="The kind of the item.")
    item: str = Field(description="The name of the item.")
    reason: str = Field(description="Why the row is in that state.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("item", "reason", mode="before")
    def validate_text(cls, value: JsonValue, info: ValidationInfo) -> str:
        """Check that a text field is a string and not empty, and strip it.

        Args:
            value (JsonValue): The raw input.
            info (ValidationInfo): The field being validated.

        Returns:
            str: The stripped text.

        Raises:
            SEInvalidModelException: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise cls.TEXT_EXCEPTIONS[str(info.field_name)](
                f"Invalid {info.field_name}: {value!r}.", "Must be a non-empty string."
            )
        return text

    @field_validator("file", mode="before")
    def validate_file(cls, value: JsonValue) -> str:
        """Check that ``file`` is a relative path with ``/`` and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SESpecCoverageFindingInvalidFile: If the value is not a relative path.
        """
        text = value.strip() if isinstance(value, str) else ""
        if (
            not text
            or "\\" in text
            or text.startswith(cls.PATH_SEPARATOR)
            or re.match(cls.DRIVE_PATTERN, text)
            or any(segment in ("", ".", "..") for segment in text.split(cls.PATH_SEPARATOR))
        ):
            raise SESpecCoverageFindingInvalidFile(
                f"Invalid file: {value!r}.",
                "Must be a relative path with forward slashes that stays inside the repository.",
            )
        return text

    @field_validator("line", mode="before")
    def validate_line(cls, value: JsonValue) -> int:
        """Check that ``line`` is an integer from ``LINE_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The line number.

        Raises:
            SESpecCoverageFindingInvalidLine: If the value is no integer, is a bool or is too small.
        """
        if value is None:
            return cls.LINE_MIN
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.LINE_MIN:
            raise SESpecCoverageFindingInvalidLine(
                f"Invalid line: {value!r}.", f"Must be an integer of at least {cls.LINE_MIN}."
            )
        return value

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> CodeItemKind:
        """Check that ``kind`` is a member of ``CodeItemKind`` or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            CodeItemKind: The member.

        Raises:
            SESpecCoverageFindingInvalidKind: If the value is no member.
        """
        if isinstance(value, CodeItemKind):
            return value
        allowed = [member.value for member in CodeItemKind]
        text: Optional[str] = value.strip() if isinstance(value, str) else None
        if text is not None and text in allowed:
            return CodeItemKind(text)
        raise SESpecCoverageFindingInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("state", mode="before")
    def validate_state(cls, value: JsonValue) -> SpecCoverageState:
        """Check that ``state`` is a member of ``SpecCoverageState`` or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            SpecCoverageState: The member.

        Raises:
            SESpecCoverageFindingInvalidState: If the value is no member.
        """
        if isinstance(value, SpecCoverageState):
            return value
        allowed = [member.value for member in SpecCoverageState]
        text: Optional[str] = value.strip() if isinstance(value, str) else None
        if text is not None and text in allowed:
            return SpecCoverageState(text)
        raise SESpecCoverageFindingInvalidState(f"Invalid state: {value!r}.", f"Must be one of {', '.join(allowed)}.")
