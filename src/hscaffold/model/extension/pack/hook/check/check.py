from __future__ import annotations

# Standard library imports
import re
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.pack.enums import CostClass
from hscaffold.model.extension.pack.hook.check.exception import (
    SEHookCheckInvalidCommand,
    SEHookCheckInvalidCostClass,
    SEHookCheckInvalidName,
    SEHookCheckInvalidNeeds,
    SEHookCheckInvalidPattern,
)
from hscaffold.model.extension.pack.relative.path.path import RelativePath


class HookCheck(BaseModel):
    """A check a language pack runs once on the changed files.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        name (str): The check's name, such as ``mypy``.
        pattern (str): A regular expression searched in each changed POSIX path.
        command (List[str]): The command, where an item ``{files}`` is replaced by the matched paths.
        needs (List[str]): The relative POSIX paths that must exist before the check runs.
        cost_class (CostClass): Whether the check is heavy or light.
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

    name: str = Field(description="The check's name, such as mypy.")
    pattern: str = Field(description="A regular expression searched in each changed POSIX path.")
    command: List[str] = Field(description="The command, where an item {files} is replaced by the matched paths.")
    needs: List[str] = Field(default_factory=list, description="The relative POSIX paths that must exist first.")
    cost_class: CostClass = Field(default=CostClass.LIGHT, description="Whether the check is heavy or light.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that the name is a non-empty string.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The stripped name.

        Raises:
            SEHookCheckInvalidName: If the value is not valid.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEHookCheckInvalidName(f"Invalid name: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("pattern", mode="before")
    def validate_pattern(cls, value: JsonValue) -> str:
        """Check that the pattern is a regular expression that compiles.

        Args:
            value (JsonValue): The raw pattern.

        Returns:
            str: The stripped pattern.

        Raises:
            SEHookCheckInvalidPattern: If the value is not valid.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEHookCheckInvalidPattern(f"Invalid pattern: {value!r}.", "Must be a non-empty regular expression.")
        try:
            re.compile(value.strip())
        except re.error as error:
            raise SEHookCheckInvalidPattern(
                f"Invalid pattern: {value!r}.", "Must be a regular expression that compiles."
            ) from error
        return value.strip()

    @field_validator("command", mode="before")
    def validate_command(cls, value: JsonValue) -> List[str]:
        """Check that the command is a non-empty list of non-empty strings.

        Args:
            value (JsonValue): The raw command.

        Returns:
            List[str]: The stripped items.

        Raises:
            SEHookCheckInvalidCommand: If the value is not valid.
        """
        if (
            not isinstance(value, (list, tuple))
            or not value
            or not all(isinstance(item, str) and item.strip() for item in value)
        ):
            raise SEHookCheckInvalidCommand(
                f"Invalid command: {value!r}.", "Must be a non-empty list of non-empty strings."
            )
        items = [str(item).strip() for item in value]
        return items

    @field_validator("needs", mode="before")
    def validate_needs(cls, value: JsonValue) -> List[str]:
        """Check that each needed path is a relative POSIX path.

        Args:
            value (JsonValue): The raw needs.

        Returns:
            List[str]: The stripped paths, empty if None.

        Raises:
            SEHookCheckInvalidNeeds: If the value is not valid.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(
            isinstance(item, str) and RelativePath().is_relative(item, allow_root=False) for item in value
        ):
            raise SEHookCheckInvalidNeeds(
                f"Invalid needs: {value!r}.", "Must be a list of relative POSIX paths inside the project."
            )
        return [str(item).strip() for item in value]

    @field_validator("cost_class", mode="before")
    def validate_cost_class(cls, value: JsonValue) -> CostClass:
        """Check that the cost class is a known one.

        Args:
            value (JsonValue): The raw cost class.

        Returns:
            CostClass: The cost class, light if None.

        Raises:
            SEHookCheckInvalidCostClass: If the value is not valid.
        """
        if value is None:
            return CostClass.LIGHT
        if isinstance(value, CostClass):
            return value
        if not isinstance(value, str) or value not in {item.value for item in CostClass}:
            raise SEHookCheckInvalidCostClass(f"Invalid cost_class: {value!r}.", "Must be one of heavy or light.")
        return CostClass(value)
