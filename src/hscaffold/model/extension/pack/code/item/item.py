from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationInfo, field_validator

# First-party imports
from hscaffold.model.extension.pack.code.item.exception import (
    SECodeItemInvalidFile,
    SECodeItemInvalidKind,
    SECodeItemInvalidLastLine,
    SECodeItemInvalidLine,
    SECodeItemInvalidName,
)
from hscaffold.model.extension.pack.enums import CodeItemKind
from hscaffold.model.extension.pack.relative.path.path import RelativePath


class CodeItem(BaseModel):
    """One item a language pack found in a source file.

    Attributes:
        model_config (ConfigDict): Forbids unknown keys and freezes the model.
        LINE_MIN (ClassVar[int]): The smallest line number, 1.
        kind (CodeItemKind): The kind of item.
        name (str): The item's name, or for a gap the reason the file could not be read.
        file (str): The relative POSIX path of the file.
        line (int): The line the item starts at.
        last_line (Optional[int]): The last line of the item, ``None`` when the scanner does not know it.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    LINE_MIN: ClassVar[int] = 1

    kind: CodeItemKind = Field(description="The kind of item.")
    name: str = Field(description="The name of the item, or the reason a gap could not be read.")
    file: str = Field(description="The relative POSIX path of the file.")
    line: int = Field(description="The line the item starts at.")
    last_line: Optional[int] = Field(default=None, description="The last line of the item, if known.")

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> JsonValue:
        """Check that the kind is a ``CodeItemKind`` or its value.

        Args:
            value (JsonValue): The raw kind, or a ``CodeItemKind``.

        Returns:
            JsonValue: The kind as a ``CodeItemKind``.

        Raises:
            SECodeItemInvalidKind: If the value is not a listed kind.
        """
        if isinstance(value, CodeItemKind):
            return value
        if isinstance(value, str):
            try:
                return CodeItemKind(value.strip())
            except ValueError:
                pass
        raise SECodeItemInvalidKind(
            f"Invalid kind: {value!r}.",
            "Must be one of: class, event, function, gap, job, route, screen, state.",
        )

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> JsonValue:
        """Check that the name is a non-empty string.

        Args:
            value (JsonValue): The raw name.

        Returns:
            JsonValue: The stripped name.

        Raises:
            SECodeItemInvalidName: If the value is not a non-empty string.
        """
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SECodeItemInvalidName(
            f"Invalid name: {value!r}.",
            "Must be a non-empty string.",
        )

    @field_validator("file", mode="before")
    def validate_file(cls, value: JsonValue) -> JsonValue:
        """Check that the file is a relative POSIX path, not the root.

        Args:
            value (JsonValue): The raw file path.

        Returns:
            JsonValue: The stripped path.

        Raises:
            SECodeItemInvalidFile: If the value is not a relative POSIX path.
        """
        if isinstance(value, str) and RelativePath().is_relative(value, allow_root=False):
            return value.strip()
        raise SECodeItemInvalidFile(
            f"Invalid file: {value!r}.",
            "Must be a relative POSIX path that is not the root.",
        )

    @field_validator("line", mode="before")
    def validate_line(cls, value: JsonValue) -> JsonValue:
        """Check that the line is an integer of at least ``LINE_MIN``.

        Args:
            value (JsonValue): The raw line.

        Returns:
            JsonValue: The line.

        Raises:
            SECodeItemInvalidLine: If the value is not an integer of at least ``LINE_MIN``.
        """
        if isinstance(value, int) and not isinstance(value, bool) and value >= cls.LINE_MIN:
            return value
        raise SECodeItemInvalidLine(
            f"Invalid line: {value!r}.",
            f"Must be an integer of at least {cls.LINE_MIN}.",
        )

    @field_validator("last_line", mode="before")
    def validate_last_line(cls, value: JsonValue, info: ValidationInfo) -> JsonValue:
        """Check that the last line is ``None`` or an integer not before the line.

        Args:
            value (JsonValue): The raw last line.
            info (ValidationInfo): The fields validated so far.

        Returns:
            JsonValue: The last line, or ``None``.

        Raises:
            SECodeItemInvalidLastLine: If the value is neither ``None`` nor an integer of at least the line.
        """
        if value is None:
            return None
        line = info.data.get("line", cls.LINE_MIN)
        if isinstance(value, int) and not isinstance(value, bool) and value >= cls.LINE_MIN and value >= line:
            return value
        raise SECodeItemInvalidLastLine(
            f"Invalid last_line: {value!r}.",
            f"Must be an integer of at least {cls.LINE_MIN} and not before the line.",
        )
