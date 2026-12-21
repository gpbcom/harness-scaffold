from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.extension.pack.merge.enums import MergeKind
from hscaffold.model.extension.pack.merge.file.exception import (
    SEMergeableFileInvalidCommand,
    SEMergeableFileInvalidKind,
    SEMergeableFileInvalidPattern,
    SEMergeableFileListWithCommand,
)


class MergeableFile(BaseModel):
    """A file of a project that tickets may change at once and merge without a conflict.

    Attributes:
        pattern (str): The name pattern, matched with ``PurePosixPath.match``.
        kind (MergeKind): How the file merges, list or generated.
        command (Optional[str]): The toolchain command that writes a generated file again.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    pattern: str = Field(
        description="The name pattern, matched with PurePosixPath.match, as pyproject.toml or .graphify/*."
    )
    kind: MergeKind = Field(description="How the file merges: list or generated.")
    command: Optional[str] = Field(
        default=None, description="The toolchain command, as install, that writes a generated file again."
    )

    @field_validator("pattern", mode="before")
    def validate_pattern(cls, value: JsonValue) -> str:
        """Check that the pattern is a non-empty string.

        Args:
            value (JsonValue): The raw pattern.

        Returns:
            str: The stripped pattern.

        Raises:
            SEMergeableFileInvalidPattern: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEMergeableFileInvalidPattern(
                f"Invalid pattern: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> MergeKind:
        """Check that the kind is a known one.

        Args:
            value (JsonValue): The raw kind.

        Returns:
            MergeKind: The kind.

        Raises:
            SEMergeableFileInvalidKind: If the value is not a merge kind.
        """
        if isinstance(value, MergeKind):
            return value
        if not isinstance(value, str) or value not in {item.value for item in MergeKind}:
            raise SEMergeableFileInvalidKind(
                f"Invalid kind: {value!r}.",
                "Must be one of generated or list.",
            )
        return MergeKind(value)

    @field_validator("command", mode="before")
    def validate_command(cls, value: JsonValue) -> Optional[str]:
        """Check that the command, when given, is a non-empty string.

        Args:
            value (JsonValue): The raw command.

        Returns:
            Optional[str]: The stripped command, or None.

        Raises:
            SEMergeableFileInvalidCommand: If the value is not None and not a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEMergeableFileInvalidCommand(
                f"Invalid command: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @model_validator(mode="after")
    def validate_list_command(self) -> MergeableFile:  # noqa: N804
        """Check that a list file names no command.

        Returns:
            MergeableFile: This file.

        Raises:
            SEMergeableFileListWithCommand: If the kind is list and a command is given.
        """
        if self.kind is MergeKind.LIST and self.command is not None:
            raise SEMergeableFileListWithCommand(
                f"Invalid command: {self.command!r}.",
                "A list file is merged by its entries and never written again by a command.",
            )
        return self
