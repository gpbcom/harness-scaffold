from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List, Optional, Type

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationInfo, field_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.pack.enums import CodeItemKind
from hscaffold.model.module.spec.inventory.item.exception import (
    SESpecInventoryItemInvalidCitations,
    SESpecInventoryItemInvalidFile,
    SESpecInventoryItemInvalidKind,
    SESpecInventoryItemInvalidLine,
    SESpecInventoryItemInvalidName,
    SESpecInventoryItemInvalidOwner,
    SESpecInventoryItemInvalidPack,
)


class SpecInventoryItem(BaseModel):
    """One item of the code the inventory lists.

    Attributes:
        UNOWNED (ClassVar[str]): The owner of an item no feature or ticket owns.
        LINE_MIN (ClassVar[int]): The smallest line number.
        PATH_SEPARATOR (ClassVar[str]): The separator of the segments of a path.
        DRIVE_PATTERN (ClassVar[str]): The pattern of a path that starts with a drive letter and a colon.
        OWNER_PATTERN (ClassVar[str]): The pattern of a feature, a ticket or no owner.
        TEXT_EXCEPTIONS (ClassVar[Dict[str, Type[SEInvalidModelException]]]): The exception of each text field.
        kind (CodeItemKind): The kind of the item.
        name (str): The name of the item.
        file (str): The source file of the item, relative, with ``/``.
        line (int): The line of the item in its file, from ``LINE_MIN``.
        citations (List[str]): The citations of the item found in the specifications.
        owner (str): The feature (``F<n>``), the ticket (``T<nn>``) or ``unowned``.
        pack (str): The pack that found the item.
    """

    UNOWNED: ClassVar[str] = "unowned"
    LINE_MIN: ClassVar[int] = 1
    PATH_SEPARATOR: ClassVar[str] = "/"
    DRIVE_PATTERN: ClassVar[str] = r"^[A-Za-z]:"
    OWNER_PATTERN: ClassVar[str] = r"^(F[0-9]+|T[0-9]+)$"
    TEXT_EXCEPTIONS: ClassVar[Dict[str, Type[SEInvalidModelException]]] = {
        "name": SESpecInventoryItemInvalidName,
        "pack": SESpecInventoryItemInvalidPack,
    }

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, validate_default=True)

    kind: CodeItemKind = Field(description="The kind of the item.")
    name: str = Field(description="The name of the item.")
    file: str = Field(description="The source file of the item.")
    line: int = Field(description="The line of the item in its file.")
    citations: List[str] = Field(default_factory=list, description="The citations of the item.")
    owner: str = Field(default="unowned", description="The feature, the ticket or unowned.")
    pack: str = Field(description="The pack that found the item.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("name", "pack", mode="before")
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
            SESpecInventoryItemInvalidFile: If the value is not a relative path.
        """
        text = value.strip() if isinstance(value, str) else ""
        if (
            not text
            or "\\" in text
            or text.startswith(cls.PATH_SEPARATOR)
            or re.match(cls.DRIVE_PATTERN, text)
            or any(segment in ("", ".", "..") for segment in text.split(cls.PATH_SEPARATOR))
        ):
            raise SESpecInventoryItemInvalidFile(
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
            SESpecInventoryItemInvalidLine: If the value is no integer, is a bool or is too small.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.LINE_MIN:
            raise SESpecInventoryItemInvalidLine(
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
            SESpecInventoryItemInvalidKind: If the value is no member.
        """
        if isinstance(value, CodeItemKind):
            return value
        allowed = [member.value for member in CodeItemKind]
        text: Optional[str] = value.strip() if isinstance(value, str) else None
        if text is not None and text in allowed:
            return CodeItemKind(text)
        raise SESpecInventoryItemInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("citations", mode="before")
    def validate_citations(cls, value: JsonValue) -> List[str]:
        """Check that ``citations`` is a list of non-empty strings and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped citations.

        Raises:
            SESpecInventoryItemInvalidCitations: If the value is no list of non-empty strings.
        """
        if value is None:
            return []
        if not isinstance(value, list) or any(not isinstance(entry, str) or not entry.strip() for entry in value):
            raise SESpecInventoryItemInvalidCitations(
                f"Invalid citations: {value!r}.", "Must be a list of non-empty strings."
            )
        return [str(entry).strip() for entry in value]

    @field_validator("owner", mode="before")
    def validate_owner(cls, value: JsonValue) -> str:
        """Check that ``owner`` is a feature, a ticket or ``unowned``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The owner.

        Raises:
            SESpecInventoryItemInvalidOwner: If the value is none of them.
        """
        if value is None:
            return cls.UNOWNED
        text = value.strip() if isinstance(value, str) else ""
        if text != cls.UNOWNED and not re.match(cls.OWNER_PATTERN, text):
            raise SESpecInventoryItemInvalidOwner(f"Invalid owner: {value!r}.", "Must be F<n>, T<nn> or unowned.")
        return text
