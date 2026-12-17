from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.rule.page.exception import (
    SERulePageInvalidCheck,
    SERulePageInvalidId,
    SERulePageInvalidRule,
    SERulePageInvalidTitle,
    SERulePageInvalidWhy,
)


class RulePage(BaseModel):
    """The page of one rule: its Rule, its Why and its Check.

    Attributes:
        ID_PATTERN (ClassVar[str]): The pattern an id matches, a prefix, a dash and a number without leading zero.
        id (str): The rule's id, such as ``TKT-1``.
        title (str): The rule's title, on one line, without its trailing full stop.
        rule (str): The Markdown of the Rule part.
        why (str): The Markdown of the Why part.
        check (str): The Markdown of the Check part.
    """

    ID_PATTERN: ClassVar[str] = r"^[A-Z][A-Z0-9]*-[1-9][0-9]*$"

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str = Field(description="The rule's id, such as TKT-1.")
    title: str = Field(description="The rule's title, on one line, without its trailing full stop.")
    rule: str = Field(description="The Markdown of the Rule part.")
    why: str = Field(description="The Markdown of the Why part.")
    check: str = Field(description="The Markdown of the Check part.")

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
            SERulePageInvalidId: If the value is no string or does not match the pattern.
        """
        text = value.strip() if isinstance(value, str) else ""
        parts = text.rsplit("-", 1)
        valid = (
            len(parts) == 2
            and parts[0][:1].isascii()
            and parts[0][:1].isupper()
            and all(char.isascii() and (char.isupper() or char.isdigit()) for char in parts[0])
            and parts[1].isascii()
            and parts[1].isdigit()
            and not parts[1].startswith("0")
        )
        if not valid:
            raise SERulePageInvalidId(f"Invalid id: {value!r}.", f"Must match {cls.ID_PATTERN}.")
        return text

    @field_validator("title", mode="before")
    def validate_title(cls, value: JsonValue) -> str:
        """Check that ``title`` is one non-empty line, and strip it and one trailing full stop.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The title.

        Raises:
            SERulePageInvalidTitle: If the value is no string, is empty or holds several lines.
        """
        text = value.strip() if isinstance(value, str) else ""
        if text.endswith("."):
            text = text[:-1].strip()
        if not text or "\n" in text or "\r" in text:
            raise SERulePageInvalidTitle(f"Invalid title: {value!r}.", "Must be a non-empty string on one line.")
        return text

    @field_validator("rule", mode="before")
    def validate_rule(cls, value: JsonValue) -> str:
        """Check that ``rule`` is non-empty Markdown and normalise its line ends.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped Markdown, with LF line ends.

        Raises:
            SERulePageInvalidRule: If the value is no string or is empty.
        """
        text = value.replace("\r\n", "\n").replace("\r", "\n").strip() if isinstance(value, str) else ""
        if not text:
            raise SERulePageInvalidRule(f"Invalid rule: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("why", mode="before")
    def validate_why(cls, value: JsonValue) -> str:
        """Check that ``why`` is non-empty Markdown and normalise its line ends.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped Markdown, with LF line ends.

        Raises:
            SERulePageInvalidWhy: If the value is no string or is empty.
        """
        text = value.replace("\r\n", "\n").replace("\r", "\n").strip() if isinstance(value, str) else ""
        if not text:
            raise SERulePageInvalidWhy(f"Invalid why: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("check", mode="before")
    def validate_check(cls, value: JsonValue) -> str:
        """Check that ``check`` is non-empty Markdown and normalise its line ends.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped Markdown, with LF line ends.

        Raises:
            SERulePageInvalidCheck: If the value is no string or is empty.
        """
        text = value.replace("\r\n", "\n").replace("\r", "\n").strip() if isinstance(value, str) else ""
        if not text:
            raise SERulePageInvalidCheck(f"Invalid check: {value!r}.", "Must be a non-empty string.")
        return text

    @property
    def anchor(self) -> str:
        """Return the anchor of the page.

        Returns:
            str: The id in lower case.
        """
        return self.id.lower()
