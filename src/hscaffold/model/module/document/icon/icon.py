from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.document.icon.enums import DocumentIconGroup
from hscaffold.model.module.document.icon.exception import (
    SEDocumentIconInvalidGroup,
    SEDocumentIconInvalidIcon,
    SEDocumentIconInvalidName,
    SEDocumentIconInvalidWords,
)


class DocumentIcon(BaseModel):
    """One entry of the document icon list: an icon of one meaning with its words.

    Attributes:
        NAME_PATTERN (str): The pattern a kebab-case name matches.
        name (str): The kebab-case name of the meaning.
        group (DocumentIconGroup): The group the icon belongs to.
        icon (str): The icon, holding no ASCII letter, no ASCII digit and no space.
        words (List[str]): The words that go with the icon, the first one written by default.
    """

    NAME_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$"

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    name: str = Field(description="The kebab-case name of the meaning.")
    group: DocumentIconGroup = Field(description="The group the icon belongs to.")
    icon: str = Field(description="The icon, holding no letter, no digit and no space.")
    words: List[str] = Field(description="The words that go with the icon, the first one written by default.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that ``name`` is a kebab-case string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEDocumentIconInvalidName: If the value is no string or is not kebab-case.
        """
        if isinstance(value, str):
            text = value.strip()
            if re.match(cls.NAME_PATTERN, text):
                return text
        raise SEDocumentIconInvalidName(f"Invalid name: {value!r}.", "Must be a kebab-case string.")

    @field_validator("group", mode="before")
    def validate_group(cls, value: JsonValue) -> DocumentIconGroup:
        """Check that ``group`` is a document icon group or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            DocumentIconGroup: The group.

        Raises:
            SEDocumentIconInvalidGroup: If the value is no group.
        """
        if isinstance(value, DocumentIconGroup):
            return value
        allowed = [group.value for group in DocumentIconGroup]
        if isinstance(value, str) and value in allowed:
            return DocumentIconGroup(value)
        raise SEDocumentIconInvalidGroup(f"Invalid group: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("icon", mode="before")
    def validate_icon(cls, value: JsonValue) -> str:
        """Check that ``icon`` is a non-empty string with no letter, no digit and no space.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped icon.

        Raises:
            SEDocumentIconInvalidIcon: If the value is no string, is empty or holds a letter, a digit or a space.
        """
        if isinstance(value, str):
            text = value.strip()
            if text and not any((char.isascii() and char.isalnum()) or char.isspace() for char in text):
                return text
        raise SEDocumentIconInvalidIcon(
            f"Invalid icon: {value!r}.", "Must be a non-empty symbol with no letter, no digit and no space."
        )

    @field_validator("words", mode="before")
    def validate_words(cls, value: JsonValue) -> List[str]:
        """Check that ``words`` is a non-empty list of distinct, non-empty strings.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped words.

        Raises:
            SEDocumentIconInvalidWords: If the value is no list, is empty or holds an invalid or repeated word.
        """
        message = "Must be a non-empty list of distinct, non-empty strings."
        if not isinstance(value, (list, tuple)) or not value:
            raise SEDocumentIconInvalidWords(f"Invalid words: {value!r}.", message)
        words = [item.strip() if isinstance(item, str) else None for item in value]
        if any(not word for word in words) or len(set(words)) != len(words):
            raise SEDocumentIconInvalidWords(f"Invalid words: {value!r}.", message)
        return [word for word in words if word]
