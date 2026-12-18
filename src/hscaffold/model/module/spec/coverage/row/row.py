from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, Optional, Type

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationInfo, field_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.pack.enums import CodeItemKind
from hscaffold.model.module.spec.coverage.row.exception import (
    SESpecCoverageRowInvalidCoveredBy,
    SESpecCoverageRowInvalidEvidenceLine,
    SESpecCoverageRowInvalidFile,
    SESpecCoverageRowInvalidItem,
    SESpecCoverageRowInvalidKind,
    SESpecCoverageRowInvalidRowLine,
)


class SpecCoverageRow(BaseModel):
    """One row of the coverage file, that says which page covers one item of the code.

    Attributes:
        LINE_MIN (ClassVar[int]): The smallest line number.
        PATH_SEPARATOR (ClassVar[str]): The separator of the segments of a path.
        DRIVE_PATTERN (ClassVar[str]): The pattern of a path that starts with a drive letter and a colon.
        TEXT_EXCEPTIONS (ClassVar[Dict[str, Type[SEInvalidModelException]]]): The exception of each text field.
        kind (CodeItemKind): The kind of the item.
        item (str): The name of the item.
        file (str): The source file of the item.
        evidence_line (int): The line of the item in its file, from ``LINE_MIN``.
        covered_by (str): The page that covers the item, empty when none does.
        row_line (int): The line of the row in the coverage file, from ``LINE_MIN``.
    """

    LINE_MIN: ClassVar[int] = 1
    PATH_SEPARATOR: ClassVar[str] = "/"
    DRIVE_PATTERN: ClassVar[str] = r"^[A-Za-z]:"
    TEXT_EXCEPTIONS: ClassVar[Dict[str, Type[SEInvalidModelException]]] = {
        "item": SESpecCoverageRowInvalidItem,
        "covered_by": SESpecCoverageRowInvalidCoveredBy,
    }

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, validate_default=True)

    kind: CodeItemKind = Field(description="The kind of the item.")
    item: str = Field(description="The name of the item.")
    file: str = Field(description="The source file of the item.")
    evidence_line: int = Field(description="The line of the item in its file.")
    covered_by: str = Field(default="", description="The page that covers the item.")
    row_line: int = Field(description="The line of the row in the coverage file.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("item", mode="before")
    def validate_item(cls, value: JsonValue, info: ValidationInfo) -> str:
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

    @field_validator("covered_by", mode="before")
    def validate_covered_by(cls, value: JsonValue, info: ValidationInfo) -> str:
        """Check that a text field is a string, and strip it.

        Args:
            value (JsonValue): The raw input.
            info (ValidationInfo): The field being validated.

        Returns:
            str: The stripped text.

        Raises:
            SEInvalidModelException: If the value is no string.
        """
        if value is None:
            return ""
        text = value.strip() if isinstance(value, str) else ""
        if not isinstance(value, str):
            raise cls.TEXT_EXCEPTIONS[str(info.field_name)](
                f"Invalid {info.field_name}: {value!r}.", "Must be a string."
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
            SESpecCoverageRowInvalidFile: If the value is not a relative path.
        """
        text = value.strip() if isinstance(value, str) else ""
        if (
            not text
            or "\\" in text
            or text.startswith(cls.PATH_SEPARATOR)
            or re.match(cls.DRIVE_PATTERN, text)
            or any(segment in ("", ".", "..") for segment in text.split(cls.PATH_SEPARATOR))
        ):
            raise SESpecCoverageRowInvalidFile(
                f"Invalid file: {value!r}.",
                "Must be a relative path with forward slashes that stays inside the repository.",
            )
        return text

    @field_validator("evidence_line", mode="before")
    def validate_evidence_line(cls, value: JsonValue) -> int:
        """Check that ``evidence_line`` is an integer from ``LINE_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The line number.

        Raises:
            SESpecCoverageRowInvalidEvidenceLine: If the value is no integer, is a bool or is too small.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.LINE_MIN:
            raise SESpecCoverageRowInvalidEvidenceLine(
                f"Invalid evidence_line: {value!r}.", f"Must be an integer of at least {cls.LINE_MIN}."
            )
        return value

    @field_validator("row_line", mode="before")
    def validate_row_line(cls, value: JsonValue) -> int:
        """Check that ``row_line`` is an integer from ``LINE_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The line number.

        Raises:
            SESpecCoverageRowInvalidRowLine: If the value is no integer, is a bool or is too small.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.LINE_MIN:
            raise SESpecCoverageRowInvalidRowLine(
                f"Invalid row_line: {value!r}.", f"Must be an integer of at least {cls.LINE_MIN}."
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
            SESpecCoverageRowInvalidKind: If the value is no member.
        """
        if isinstance(value, CodeItemKind):
            return value
        allowed = [member.value for member in CodeItemKind]
        text: Optional[str] = value.strip() if isinstance(value, str) else None
        if text is not None and text in allowed:
            return CodeItemKind(text)
        raise SESpecCoverageRowInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {', '.join(allowed)}.")
