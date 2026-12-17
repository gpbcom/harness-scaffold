from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.rule.entry.exception import (
    SERuleEntryInvalidId,
    SERuleEntryInvalidLine,
    SERuleEntryInvalidRetired,
    SERuleEntryInvalidStatement,
    SERuleEntryInvalidTitle,
)


class RuleEntry(BaseModel):
    """One rule of the index: its id, its title, its statement and whether it is retired.

    Attributes:
        ID_PATTERN (ClassVar[str]): The pattern an id matches, a prefix, a dash and a number without leading zero.
        LINE_MIN (ClassVar[int]): The smallest line number, lines being 1-based.
        id (str): The rule's id, such as ``TKT-1``.
        title (str): The rule's title, on one line, without its trailing full stop.
        statement (str): The rule's statement, one or several lines.
        retired (bool): Whether the rule is retired.
        line (Optional[int]): The 1-based line of the entry in the index, ``None`` when unknown.
    """

    ID_PATTERN: ClassVar[str] = r"^[A-Z][A-Z0-9]*-[1-9][0-9]*$"
    LINE_MIN: ClassVar[int] = 1

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str = Field(description="The rule's id, such as TKT-1.")
    title: str = Field(description="The rule's title, on one line, without its trailing full stop.")
    statement: str = Field(description="The rule's statement, one or several lines.")
    retired: bool = Field(default=False, description="Whether the rule is retired.")
    line: Optional[int] = Field(default=None, description="The 1-based line of the entry in the index.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that ``id`` matches the id pattern and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped id.

        Raises:
            SERuleEntryInvalidId: If the value is no string or does not match the pattern.
        """
        text = value.strip() if isinstance(value, str) else ""
        parts = text.rsplit("-", 1)
        valid = (
            len(parts) == 2
            and parts[0][:1].isascii()
            and parts[0][:1].isupper()
            and all(char.isascii() and (char.isupper() or char.isdigit() or char == "-") for char in parts[0])
            and not parts[0].endswith("-")
            and parts[1].isascii()
            and parts[1].isdigit()
            and not parts[1].startswith("0")
        )
        if not valid:
            raise SERuleEntryInvalidId(f"Invalid id: {value!r}.", f"Must match {cls.ID_PATTERN}.")
        return text

    @field_validator("title", mode="before")
    def validate_title(cls, value: JsonValue) -> str:
        """Check that ``title`` is one non-empty line, and strip it and one trailing full stop.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The title.

        Raises:
            SERuleEntryInvalidTitle: If the value is no string, is empty or holds several lines.
        """
        text = value.strip() if isinstance(value, str) else ""
        if text.endswith("."):
            text = text[:-1].strip()
        if not text or "\n" in text or "\r" in text:
            raise SERuleEntryInvalidTitle(f"Invalid title: {value!r}.", "Must be a non-empty string on one line.")
        return text

    @field_validator("statement", mode="before")
    def validate_statement(cls, value: JsonValue) -> str:
        """Check that ``statement`` is not empty and normalise its lines.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The statement, with LF line ends and each line right-stripped.

        Raises:
            SERuleEntryInvalidStatement: If the value is no string or is empty.
        """
        text = ""
        if isinstance(value, str):
            lines = value.replace("\r\n", "\n").replace("\r", "\n").split("\n")
            text = "\n".join(line.rstrip() for line in lines).strip()
        if not text:
            raise SERuleEntryInvalidStatement(f"Invalid statement: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("retired", mode="before")
    def validate_retired(cls, value: JsonValue) -> bool:
        """Check that ``retired`` is a boolean, ``None`` giving ``False``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag.

        Raises:
            SERuleEntryInvalidRetired: If the value is not a boolean.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SERuleEntryInvalidRetired(f"Invalid retired: {value!r}.", "Must be a boolean.")
        return value

    @field_validator("line", mode="before")
    def validate_line(cls, value: JsonValue) -> Optional[int]:
        """Check that ``line`` is an integer of at least ``LINE_MIN``, ``None`` staying ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[int]: The line number.

        Raises:
            SERuleEntryInvalidLine: If the value is a boolean, no integer or below ``LINE_MIN``.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.LINE_MIN:
            raise SERuleEntryInvalidLine(f"Invalid line: {value!r}.", f"Must be an integer of at least {cls.LINE_MIN}.")
        return value

    @property
    def anchor(self) -> str:
        """Return the anchor of the entry.

        Returns:
            str: The id in lower case.
        """
        return self.id.lower()

    @property
    def prefix(self) -> str:
        """Return the prefix of the id.

        Returns:
            str: The part of the id before its last dash.
        """
        return self.id.rsplit("-", 1)[0]

    @property
    def number(self) -> int:
        """Return the number of the id.

        Returns:
            int: The part of the id after its last dash.
        """
        return int(self.id.rsplit("-", 1)[1])

    @property
    def statement_lines(self) -> int:
        """Return the number of lines of the statement.

        Returns:
            int: The number of lines.
        """
        return len(self.statement.split("\n"))
