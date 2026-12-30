from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.lifecycle.own.clash.enums import ClashChoice
from hscaffold.model.module.lifecycle.own.clash.exception import (
    SENameClashInvalidChoice,
    SENameClashInvalidHiddenCommand,
    SENameClashInvalidPath,
    SENameClashInvalidRenamedTo,
    SENameClashSamePath,
)


class NameClash(BaseModel):
    """A file of the team that takes the name of one of the harness, and the person's choice (BR-F2-07).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38), by Python name too.
        PATH_PATTERN (ClassVar[str]): The pattern a path matches in full: relative, with ``/``, with no drive
            letter and no empty, ``.`` or ``..`` segment.
        path (str): The path of the team's file, which is also the harness's, relative to the scope root.
        renamed_to (str): The final path the team's file takes on a rename, shown in the preview.
        choice (ClashChoice): What the person chose.
        hidden_command (Optional[str]): The harness command that a kept override hides, ``None`` for none.
    """

    PATH_PATTERN: ClassVar[str] = r"(?![A-Za-z]:)(?!\.\.?(?:/|\Z))[^/\\]+(?:/(?!\.\.?(?:/|\Z))[^/\\]+)*"

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    path: str = Field(description="The path of the team's file, relative to the scope root, with /.")
    renamed_to: str = Field(description="The final path the team's file takes on a rename.")
    choice: ClashChoice = Field(default=ClashChoice.RENAME, description="What the person chose.")
    hidden_command: Optional[str] = Field(default=None, description="The harness command a kept override hides.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` is a relative path with ``/``, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SENameClashInvalidPath: If the value is no string or does not match ``PATH_PATTERN``.
        """
        if not isinstance(value, str) or not re.fullmatch(cls.PATH_PATTERN, value.strip()):
            raise SENameClashInvalidPath(
                f"Invalid path: {value!r}.", "Must be a relative path with / separators and no . or .. part."
            )
        return value.strip()

    @field_validator("renamed_to", mode="before")
    def validate_renamed_to(cls, value: JsonValue) -> str:
        """Check that ``renamed_to`` is a relative path with ``/``, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SENameClashInvalidRenamedTo: If the value is no string or does not match ``PATH_PATTERN``.
        """
        if not isinstance(value, str) or not re.fullmatch(cls.PATH_PATTERN, value.strip()):
            raise SENameClashInvalidRenamedTo(
                f"Invalid renamed_to: {value!r}.", "Must be a relative path with / separators and no . or .. part."
            )
        return value.strip()

    @field_validator("choice", mode="before")
    def validate_choice(cls, value: JsonValue) -> ClashChoice:
        """Check that ``choice`` is a clash choice or its value, and default ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ClashChoice: The choice.

        Raises:
            SENameClashInvalidChoice: If the value is no clash choice.
        """
        if value is None:
            return ClashChoice.RENAME
        if isinstance(value, ClashChoice):
            return value
        allowed = [choice.value for choice in ClashChoice]
        if isinstance(value, str) and value.strip() in allowed:
            return ClashChoice(value.strip())
        raise SENameClashInvalidChoice(f"Invalid choice: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("hidden_command", mode="before")
    def validate_hidden_command(cls, value: JsonValue) -> Optional[str]:
        """Check that ``hidden_command`` is absent or a non-empty text, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: ``None``, or the stripped command.

        Raises:
            SENameClashInvalidHiddenCommand: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SENameClashInvalidHiddenCommand(
                f"Invalid hidden_command: {value!r}.", "Must be a non-empty string or None."
            )
        return value.strip()

    @model_validator(mode="after")
    def validate_distinct_paths(self) -> NameClash:  # noqa: N804
        """Check that a rename gives the team's file another path.

        Returns:
            NameClash: The clash, unchanged.

        Raises:
            SENameClashSamePath: If ``renamed_to`` equals ``path``.
        """
        if self.renamed_to == self.path:
            raise SENameClashSamePath(
                f"Invalid renamed_to: {self.renamed_to!r}.", "Must be a path other than the one of path."
            )
        return self
