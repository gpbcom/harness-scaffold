from __future__ import annotations

# Standard library imports
import re
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.pack.hook.formatter.exception import (
    SEHookFormatterInvalidCommand,
    SEHookFormatterInvalidName,
    SEHookFormatterInvalidNeeds,
    SEHookFormatterInvalidPattern,
)
from hscaffold.model.extension.pack.relative.path.path import RelativePath


class HookFormatter(BaseModel):
    """A formatter a language pack runs on each edited file.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        name (str): The formatter's name, such as ``ruff``.
        pattern (str): A regular expression searched in the POSIX path of the edited file.
        command (List[str]): The command, at least one item holding ``{file}``.
        needs (List[str]): The relative POSIX paths that must exist before the formatter runs.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    name: str = Field(description="The formatter's name, such as ruff.")
    pattern: str = Field(description="A regular expression searched in the POSIX path of the edited file.")
    command: List[str] = Field(description="The command, at least one item holding {file}.")
    needs: List[str] = Field(default_factory=list, description="The relative POSIX paths that must exist first.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that the name is a non-empty string.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The stripped name.

        Raises:
            SEHookFormatterInvalidName: If the value is not valid.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEHookFormatterInvalidName(f"Invalid name: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("pattern", mode="before")
    def validate_pattern(cls, value: JsonValue) -> str:
        """Check that the pattern is a regular expression that compiles.

        Args:
            value (JsonValue): The raw pattern.

        Returns:
            str: The stripped pattern.

        Raises:
            SEHookFormatterInvalidPattern: If the value is not valid.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEHookFormatterInvalidPattern(
                f"Invalid pattern: {value!r}.", "Must be a non-empty regular expression."
            )
        try:
            re.compile(value.strip())
        except re.error as error:
            raise SEHookFormatterInvalidPattern(
                f"Invalid pattern: {value!r}.", "Must be a regular expression that compiles."
            ) from error
        return value.strip()

    @field_validator("command", mode="before")
    def validate_command(cls, value: JsonValue) -> List[str]:
        """Check that the command is a list of non-empty strings with a ``{file}`` item.

        Args:
            value (JsonValue): The raw command.

        Returns:
            List[str]: The stripped items.

        Raises:
            SEHookFormatterInvalidCommand: If the value is not valid.
        """
        if (
            not isinstance(value, (list, tuple))
            or not value
            or not all(isinstance(item, str) and item.strip() for item in value)
        ):
            raise SEHookFormatterInvalidCommand(
                f"Invalid command: {value!r}.", "Must be a non-empty list of non-empty strings."
            )
        items = [str(item).strip() for item in value]
        if not any("{file}" in item for item in items):
            raise SEHookFormatterInvalidCommand(
                f"Invalid command: {value!r}.", "Must hold at least one item with {file}."
            )
        return items

    @field_validator("needs", mode="before")
    def validate_needs(cls, value: JsonValue) -> List[str]:
        """Check that each needed path is a relative POSIX path.

        Args:
            value (JsonValue): The raw needs.

        Returns:
            List[str]: The stripped paths, empty if None.

        Raises:
            SEHookFormatterInvalidNeeds: If the value is not valid.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(
            isinstance(item, str) and RelativePath().is_relative(item, allow_root=False) for item in value
        ):
            raise SEHookFormatterInvalidNeeds(
                f"Invalid needs: {value!r}.", "Must be a list of relative POSIX paths inside the project."
            )
        return [str(item).strip() for item in value]
