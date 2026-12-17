from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.spec.check.enums import SpecCheckName
from hscaffold.model.module.spec.check.finding.exception import (
    SESpecFindingInvalidCheck,
    SESpecFindingInvalidLine,
    SESpecFindingInvalidMessage,
    SESpecFindingInvalidPage,
)


class SpecFinding(BaseModel):
    """One problem a check of the specifications found.

    Attributes:
        LINE_MIN (ClassVar[int]): The smallest line number.
        PATH_SEPARATOR (ClassVar[str]): The separator of the segments of a path.
        DRIVE_PATTERN (ClassVar[str]): The pattern of a path that starts with a drive letter and a colon.
        LINE_BREAKS (ClassVar[str]): The characters a message never holds.
        page (str): The path of the page, relative to the specifications folder, with ``/``.
        line (int): The line of the page the finding is about, from ``LINE_MIN``.
        check (SpecCheckName): The check that found it.
        message (str): What is wrong, on one line.
    """

    LINE_MIN: ClassVar[int] = 1
    PATH_SEPARATOR: ClassVar[str] = "/"
    DRIVE_PATTERN: ClassVar[str] = r"^[A-Za-z]:"
    LINE_BREAKS: ClassVar[str] = "\r\n"

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, validate_default=True)

    page: str = Field(description="The path of the page, relative to the specifications folder.")
    line: int = Field(description="The line of the page the finding is about.")
    check: SpecCheckName = Field(description="The check that found it.")
    message: str = Field(description="What is wrong, on one line.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("page", mode="before")
    def validate_page(cls, value: JsonValue) -> str:
        """Check that ``page`` is a relative path inside the specifications folder and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SESpecFindingInvalidPage: If the value is not a relative path.
        """
        text = value.strip() if isinstance(value, str) else ""
        if (
            not text
            or "\\" in text
            or text.startswith(cls.PATH_SEPARATOR)
            or re.match(cls.DRIVE_PATTERN, text)
            or any(segment in ("", ".", "..") for segment in text.split(cls.PATH_SEPARATOR))
        ):
            raise SESpecFindingInvalidPage(
                f"Invalid page: {value!r}.",
                "Must be a relative path with forward slashes that stays inside the specifications folder.",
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
            SESpecFindingInvalidLine: If the value is no integer, is a bool or is too small.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.LINE_MIN:
            raise SESpecFindingInvalidLine(
                f"Invalid line: {value!r}.", f"Must be an integer of at least {cls.LINE_MIN}."
            )
        return value

    @field_validator("check", mode="before")
    def validate_check(cls, value: JsonValue) -> SpecCheckName:
        """Check that ``check`` is a check name or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            SpecCheckName: The check name.

        Raises:
            SESpecFindingInvalidCheck: If the value is no check name.
        """
        if isinstance(value, SpecCheckName):
            return value
        allowed = [name.value for name in SpecCheckName]
        text: Optional[str] = value.strip() if isinstance(value, str) else None
        if text is not None and text in allowed:
            return SpecCheckName(text)
        raise SESpecFindingInvalidCheck(f"Invalid check: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("message", mode="before")
    def validate_message(cls, value: JsonValue) -> str:
        """Check that ``message`` is a non-empty one-line string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped message.

        Raises:
            SESpecFindingInvalidMessage: If the value is no string, is empty or holds a line break.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text or any(character in text for character in cls.LINE_BREAKS):
            raise SESpecFindingInvalidMessage(f"Invalid message: {value!r}.", "Must be a non-empty single line.")
        return text
