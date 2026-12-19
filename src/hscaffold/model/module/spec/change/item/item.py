from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.spec.change.item.exception import (
    SESpecChangeItemInvalidId,
    SESpecChangeItemInvalidText,
    SESpecChangeItemNoHeading,
)


class SpecChangeItem(BaseModel):
    """One item of a change proposal: the ID of a page and its whole new text.

    Attributes:
        ID_PATTERN (ClassVar[str]): The pattern of an ID.
        HEADING_START (ClassVar[str]): What the heading starts with.
        id (str): The ID of the item.
        text (str): The text of the page, whose first line is its heading.
    """

    ID_PATTERN: ClassVar[str] = r"^[A-Z]+(?:-[FT]\d+-)?\d+$"
    HEADING_START: ClassVar[str] = "# "

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, validate_default=True)

    id: str = Field(description="The ID of the item.")
    text: str = Field(description="The text of the page, whose first line is its heading.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that ``id`` matches ``ID_PATTERN`` and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped ID.

        Raises:
            SESpecChangeItemInvalidId: If the value is no string or matches no ID.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.match(cls.ID_PATTERN, text):
            raise SESpecChangeItemInvalidId(f"Invalid id: {value!r}.", "Must be an ID such as BR-F4-12 or D47.")
        return text

    @field_validator("text", mode="before")
    def validate_text(cls, value: JsonValue) -> str:
        """Check that ``text`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SESpecChangeItemInvalidText: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SESpecChangeItemInvalidText(f"Invalid text: {value!r}.", "Must be a non-empty string.")
        return text

    @model_validator(mode="after")
    def validate_heading(self) -> SpecChangeItem:  # noqa: N804
        """Check that the first line of ``text`` is the heading of the item's own ID.

        Returns:
            SpecChangeItem: The item itself.

        Raises:
            SESpecChangeItemNoHeading: If the first line is not ``# <icon> <id> <title>``.
        """
        if not re.match(rf"^# \S+ {re.escape(self.id)} \S", self.heading):
            raise SESpecChangeItemNoHeading(
                f"Invalid text: {self.heading!r}.", f"Must start with a heading '# <icon> {self.id} <title>'."
            )
        return self

    @property
    def heading(self) -> str:
        """Get the first line of the text, the heading.

        Returns:
            str: The heading.
        """
        return self.text.split("\n", 1)[0].strip()

    @property
    def title(self) -> str:
        """Get the words of the heading after the ID.

        Returns:
            str: The title.
        """
        return self.heading.split(f" {self.id} ", 1)[-1].strip()
