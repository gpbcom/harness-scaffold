from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.extension.pack.relative.path.path import RelativePath
from hscaffold.model.module.adoption.importer.item.exception import (
    SEImportItemInvalidFile,
    SEImportItemInvalidKind,
    SEImportItemInvalidLine,
    SEImportItemInvalidOwner,
    SEImportItemInvalidReason,
    SEImportItemInvalidSourceId,
    SEImportItemInvalidText,
    SEImportItemInvalidTitle,
    SEImportItemNoReason,
)


class ImportItem(BaseModel):
    """One item a BMAD or OpenSpec source states (UC-F2-08).

    Attributes:
        LINE_MIN (int): The smallest line number, 1.
        OWNER_PATTERN (str): The shape of an owner, a capability ``F<n>`` or a technical capability ``T<nn>``.
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38), by Python name too.
        source_id (str): The ID the source gives the item, on one line.
        kind (Optional[str]): The code of the specification kind, lower-cased, ``None`` when no page kind fits.
        owner (Optional[str]): The capability that owns the page, upper-cased, set by the planner.
        title (str): The item's title, on one line.
        text (str): The source statement, which may span lines.
        file (str): The source file relative to the project root, with ``/``.
        line (int): The line of the statement in the file, at least ``LINE_MIN``.
        reason (Optional[str]): Why the item is not imported, on one line, ``None`` for an imported item.
    """

    LINE_MIN: ClassVar[int] = 1
    OWNER_PATTERN: ClassVar[str] = r"^(F[1-9][0-9]*|T[0-9]{2})$"

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    source_id: str = Field(description="The ID the source gives the item, on one line.")
    kind: Optional[str] = Field(default=None, description="The code of the specification kind, or None.")
    owner: Optional[str] = Field(default=None, description="The capability that owns the page, set by the planner.")
    title: str = Field(description="The item's title, on one line.")
    text: str = Field(description="The source statement, which may span lines.")
    file: str = Field(description="The source file relative to the project root, with /.")
    line: int = Field(description="The line of the statement in the file.")
    reason: Optional[str] = Field(default=None, description="Why the item is not imported, on one line.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("source_id", mode="before")
    def validate_source_id(cls, value: JsonValue) -> str:
        """Check that ``source-id`` is a non-empty text on one line, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped ID.

        Raises:
            SEImportItemInvalidSourceId: If the value is no string, is empty or spans lines.
        """
        if not isinstance(value, str) or not value.strip() or len(value.strip().splitlines()) > 1:
            raise SEImportItemInvalidSourceId(
                f"Invalid source-id: {value!r}.", "Must be a non-empty string on one line."
            )
        return value.strip()

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> Optional[str]:
        """Keep ``None`` and check that any other ``kind`` is a non-empty text, lower-cased.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The lower-cased code, or ``None``.

        Raises:
            SEImportItemInvalidKind: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEImportItemInvalidKind(f"Invalid kind: {value!r}.", "Must be None or a non-empty string.")
        return value.strip().lower()

    @field_validator("owner", mode="before")
    def validate_owner(cls, value: JsonValue) -> Optional[str]:
        """Keep ``None`` and check that any other ``owner`` is a capability or technical capability, upper-cased.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The upper-cased owner, or ``None``.

        Raises:
            SEImportItemInvalidOwner: If the value is neither ``None`` nor an owner such as ``F2`` or ``T07``.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not re.match(cls.OWNER_PATTERN, value.strip().upper()):
            raise SEImportItemInvalidOwner(f"Invalid owner: {value!r}.", "Must be None, F<n> or T<nn>.")
        return value.strip().upper()

    @field_validator("title", mode="before")
    def validate_title(cls, value: JsonValue) -> str:
        """Check that ``title`` is a non-empty text on one line, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped title.

        Raises:
            SEImportItemInvalidTitle: If the value is no string, is empty or spans lines.
        """
        if not isinstance(value, str) or not value.strip() or len(value.strip().splitlines()) > 1:
            raise SEImportItemInvalidTitle(f"Invalid title: {value!r}.", "Must be a non-empty string on one line.")
        return value.strip()

    @field_validator("text", mode="before")
    def validate_text(cls, value: JsonValue) -> str:
        """Check that ``text`` is a non-empty text, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEImportItemInvalidText: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEImportItemInvalidText(f"Invalid text: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("file", mode="before")
    def validate_file(cls, value: JsonValue) -> str:
        """Check that ``file`` is a relative POSIX path, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEImportItemInvalidFile: If the value is no string or no relative path.
        """
        if not isinstance(value, str) or not RelativePath().is_relative(value, allow_root=False):
            raise SEImportItemInvalidFile(
                f"Invalid file: {value!r}.", "Must be a relative path with / separators and no .. part."
            )
        return value.strip()

    @field_validator("line", mode="before")
    def validate_line(cls, value: JsonValue) -> int:
        """Check that ``line`` is an integer of at least ``LINE_MIN``, and refuse a bool.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The line number.

        Raises:
            SEImportItemInvalidLine: If the value is no integer, is a bool or is below ``LINE_MIN``.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.LINE_MIN:
            raise SEImportItemInvalidLine(
                f"Invalid line: {value!r}.", f"Must be an integer of at least {cls.LINE_MIN}."
            )
        return value

    @field_validator("reason", mode="before")
    def validate_reason(cls, value: JsonValue) -> Optional[str]:
        """Keep ``None`` and check that any other ``reason`` is a non-empty text on one line.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped reason, or ``None``.

        Raises:
            SEImportItemInvalidReason: If the value is neither ``None`` nor a non-empty string on one line.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip() or len(value.strip().splitlines()) > 1:
            raise SEImportItemInvalidReason(
                f"Invalid reason: {value!r}.", "Must be None or a non-empty string on one line."
            )
        return value.strip()

    @model_validator(mode="after")
    def validate_reason_given(self) -> ImportItem:  # noqa: N804
        """Check that an item with no kind says why it is not imported.

        Returns:
            ImportItem: The item.

        Raises:
            SEImportItemNoReason: If the kind and the reason are both ``None``.
        """
        if self.kind is None and self.reason is None:
            raise SEImportItemNoReason("Invalid item: it has no kind and no reason.", "Give a reason.")
        return self
