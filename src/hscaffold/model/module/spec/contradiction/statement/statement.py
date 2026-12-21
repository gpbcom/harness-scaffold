from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator

# First-party imports
from hscaffold.model.module.spec.contradiction.statement.exception import (
    SEContradictionStatementInvalidIds,
    SEContradictionStatementInvalidLine,
    SEContradictionStatementInvalidPage,
    SEContradictionStatementInvalidText,
    SEContradictionStatementInvalidValues,
)
from hscaffold.model.module.spec.contradiction.value.exception import SEInvalidStatementValueException
from hscaffold.model.module.spec.contradiction.value.value import StatementValue


class ContradictionStatement(BaseModel):
    """One line of a page that states something, with the ids it mentions and the values it holds.

    Attributes:
        LINE_MIN (ClassVar[int]): The smallest line number.
        PATH_SEPARATOR (ClassVar[str]): The separator of the segments of a path.
        DRIVE_PATTERN (ClassVar[str]): The pattern of a path that starts with a drive letter and a colon.
        page (str): The path of the page, relative, with ``/``.
        line (int): The line of the page, from ``LINE_MIN``.
        text (str): The text of the line, on one line.
        ids (List[str]): The ids the line mentions, sorted and unique.
        values (List[StatementValue]): The values the line holds.
    """

    LINE_MIN: ClassVar[int] = 1
    PATH_SEPARATOR: ClassVar[str] = "/"
    DRIVE_PATTERN: ClassVar[str] = r"^[A-Za-z]:"

    model_config = ConfigDict(extra="forbid", frozen=True)

    page: str = Field(description="The path of the page, relative, with forward slashes.")
    line: int = Field(description="The line of the page.")
    text: str = Field(description="The text of the line, on one line.")
    ids: List[str] = Field(description="The ids the line mentions, sorted and unique.")
    values: List[StatementValue] = Field(default_factory=list, description="The values the line holds.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("page", mode="before")
    def validate_page(cls, value: JsonValue) -> str:
        """Check that ``page`` is a relative path and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEContradictionStatementInvalidPage: If the value is not a relative path.
        """
        text = value.strip() if isinstance(value, str) else ""
        if (
            not text
            or "\\" in text
            or text.startswith(cls.PATH_SEPARATOR)
            or re.match(cls.DRIVE_PATTERN, text)
            or any(segment in ("", ".", "..") for segment in text.split(cls.PATH_SEPARATOR))
        ):
            raise SEContradictionStatementInvalidPage(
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
            SEContradictionStatementInvalidLine: If the value is no integer, is a bool or is too small.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.LINE_MIN:
            raise SEContradictionStatementInvalidLine(
                f"Invalid line: {value!r}.", f"Must be an integer of at least {cls.LINE_MIN}."
            )
        return value

    @field_validator("text", mode="before")
    def validate_text(cls, value: JsonValue) -> str:
        """Check that ``text`` is a non-empty one-line string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEContradictionStatementInvalidText: If the value is no string, is empty or holds a line break.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text or "\r" in text or "\n" in text:
            raise SEContradictionStatementInvalidText(f"Invalid text: {value!r}.", "Must be a non-empty single line.")
        return text

    @field_validator("ids", mode="before")
    def validate_ids(cls, value: JsonValue) -> List[str]:
        """Check that ``ids`` holds at least one id without whitespace, and sort it without duplicates.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The sorted, unique ids.

        Raises:
            SEContradictionStatementInvalidIds: If the value is no list, is empty or holds a bad id.
        """
        if not isinstance(value, (list, tuple)) or not value:
            raise SEContradictionStatementInvalidIds(f"Invalid ids: {value!r}.", "Must be a list of at least one id.")
        ids: List[str] = []
        for item in value:
            text = item.strip() if isinstance(item, str) else ""
            if not text or re.search(r"\s", text):
                raise SEContradictionStatementInvalidIds(
                    f"Invalid ids: {item!r}.", "Must be a non-empty string with no whitespace."
                )
            ids.append(text)
        return sorted(set(ids))

    @field_validator("values", mode="before")
    def validate_values(cls, value: JsonValue) -> List[StatementValue]:
        """Check that ``values`` holds statement values or mappings of one, ``None`` becoming an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[StatementValue]: The values.

        Raises:
            SEContradictionStatementInvalidValues: If the value is no list or holds a bad value.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)):
            raise SEContradictionStatementInvalidValues(f"Invalid values: {value!r}.", "Must be a list of values.")
        values: List[StatementValue] = []
        for item in value:
            if isinstance(item, StatementValue):
                values.append(item)
                continue
            if not isinstance(item, dict):
                raise SEContradictionStatementInvalidValues(
                    f"Invalid values: {item!r}.", "Must be a statement value or a mapping of one."
                )
            try:
                values.append(StatementValue.model_validate(item))
            except (SEInvalidStatementValueException, ValidationError) as error:
                raise SEContradictionStatementInvalidValues(
                    f"Invalid values: {item!r}.", "Must be a valid statement value."
                ) from error
        return values
