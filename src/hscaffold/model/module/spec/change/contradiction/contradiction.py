from __future__ import annotations

# Standard library imports
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.spec.change.contradiction.exception import (
    SESpecChangeContradictionInvalidFinding,
    SESpecChangeContradictionInvalidLine,
    SESpecChangeContradictionInvalidOptions,
    SESpecChangeContradictionInvalidOtherLine,
    SESpecChangeContradictionInvalidOtherPage,
    SESpecChangeContradictionInvalidPage,
)


class SpecChangeContradiction(BaseModel):
    """One contradiction between two pages, to ask the person about.

    Attributes:
        LINE_MIN (ClassVar[int]): The smallest line number of the first page.
        OTHER_LINE_MIN (ClassVar[int]): The smallest line number of the other page.
        OPTIONS_MIN (ClassVar[int]): The fewest options to choose from.
        LINE_BREAKS (ClassVar[str]): The characters a finding never holds.
        page (str): The page that holds the first statement.
        line (int): The line of the first statement.
        other_page (str): The page that holds the other statement.
        other_line (int): The line of the other statement.
        finding (str): What the two statements disagree on, on one line.
        options (List[str]): The answers to choose from, the first being the recommended one.
    """

    LINE_MIN: ClassVar[int] = 1
    OTHER_LINE_MIN: ClassVar[int] = 1
    OPTIONS_MIN: ClassVar[int] = 2
    LINE_BREAKS: ClassVar[str] = "\r\n"

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, validate_default=True)

    page: str = Field(description="The page that holds the first statement.")
    line: int = Field(description="The line of the first statement.")
    other_page: str = Field(description="The page that holds the other statement.")
    other_line: int = Field(description="The line of the other statement.")
    finding: str = Field(description="What the two statements disagree on, on one line.")
    options: List[str] = Field(description="The answers to choose from, the first being the recommended one.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("page", mode="before")
    def validate_page(cls, value: JsonValue) -> str:
        """Check that ``page`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped page.

        Raises:
            SESpecChangeContradictionInvalidPage: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SESpecChangeContradictionInvalidPage(f"Invalid page: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("other_page", mode="before")
    def validate_other_page(cls, value: JsonValue) -> str:
        """Check that ``other_page`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped page.

        Raises:
            SESpecChangeContradictionInvalidOtherPage: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SESpecChangeContradictionInvalidOtherPage(
                f"Invalid other_page: {value!r}.", "Must be a non-empty string."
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
            SESpecChangeContradictionInvalidLine: If the value is no integer, is a bool or is too small.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.LINE_MIN:
            raise SESpecChangeContradictionInvalidLine(
                f"Invalid line: {value!r}.", f"Must be an integer of at least {cls.LINE_MIN}."
            )
        return value

    @field_validator("other_line", mode="before")
    def validate_other_line(cls, value: JsonValue) -> int:
        """Check that ``other_line`` is an integer from ``OTHER_LINE_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The line number.

        Raises:
            SESpecChangeContradictionInvalidOtherLine: If the value is no integer, is a bool or is too small.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.OTHER_LINE_MIN:
            raise SESpecChangeContradictionInvalidOtherLine(
                f"Invalid other_line: {value!r}.", f"Must be an integer of at least {cls.OTHER_LINE_MIN}."
            )
        return value

    @field_validator("finding", mode="before")
    def validate_finding(cls, value: JsonValue) -> str:
        """Check that ``finding`` is a non-empty one-line string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped finding.

        Raises:
            SESpecChangeContradictionInvalidFinding: If the value is no string, is empty or holds a line break.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text or any(character in text for character in cls.LINE_BREAKS):
            raise SESpecChangeContradictionInvalidFinding(
                f"Invalid finding: {value!r}.", "Must be a non-empty single line."
            )
        return text

    @field_validator("options", mode="before")
    def validate_options(cls, value: JsonValue) -> List[str]:
        """Check that ``options`` holds at least ``OPTIONS_MIN`` non-empty strings and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped options, in order.

        Raises:
            SESpecChangeContradictionInvalidOptions: If the value is no list, is too short or holds a bad option.
        """
        if (
            not isinstance(value, list)
            or len(value) < cls.OPTIONS_MIN
            or not all(isinstance(option, str) and option.strip() for option in value)
        ):
            raise SESpecChangeContradictionInvalidOptions(
                f"Invalid options: {value!r}.", f"Must be a list of at least {cls.OPTIONS_MIN} non-empty strings."
            )
        return [str(option).strip() for option in value]
