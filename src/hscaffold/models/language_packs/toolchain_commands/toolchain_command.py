from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.models.language_packs.enums import CostClass
from hscaffold.models.language_packs.relative_paths.relative_path import RelativePath
from hscaffold.models.language_packs.toolchain_commands.exceptions import (
    SEToolchainCommandInvalidArguments,
    SEToolchainCommandInvalidCostClass,
    SEToolchainCommandInvalidName,
    SEToolchainCommandInvalidWorkingFolder,
)


class ToolchainCommand(BaseModel):
    """A command line of a language's toolchain, which the engine runs.

    Attributes:
        name (str): The command's name, such as ``lint`` or ``test``.
        arguments (List[str]): The program and its arguments, never one shell string.
        working_folder (str): The relative folder the command runs in.
        cost_class (CostClass): Whether the command is heavy or light.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    name: str = Field(description="The command's name, such as lint or test.")
    arguments: List[str] = Field(description="The program and its arguments, never one shell string.")
    working_folder: str = Field(default=".", description="The relative folder the command runs in.")
    cost_class: CostClass = Field(default=CostClass.LIGHT, description="Whether the command is heavy or light.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that the name is a non-empty string.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The stripped name.

        Raises:
            SEToolchainCommandInvalidName: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEToolchainCommandInvalidName(
                f"Invalid name: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("arguments", mode="before")
    def validate_arguments(cls, value: JsonValue) -> List[str]:
        """Check that the arguments are a non-empty list of non-empty strings.

        Args:
            value (JsonValue): The raw arguments.

        Returns:
            List[str]: The stripped arguments.

        Raises:
            SEToolchainCommandInvalidArguments: If the value is not such a list.
        """
        if (
            not isinstance(value, (list, tuple))
            or not value
            or not all(isinstance(item, str) and item.strip() for item in value)
        ):
            raise SEToolchainCommandInvalidArguments(
                f"Invalid arguments: {value!r}.",
                "Must be a non-empty list of non-empty strings.",
            )
        return [str(item).strip() for item in value]

    @field_validator("working_folder", mode="before")
    def validate_working_folder(cls, value: JsonValue) -> str:
        """Check that the working folder is a relative POSIX path.

        Args:
            value (JsonValue): The raw working folder.

        Returns:
            str: The stripped working folder, ``.`` if None.

        Raises:
            SEToolchainCommandInvalidWorkingFolder: If the value is not a relative path.
        """
        if value is None:
            return "."
        if not isinstance(value, str) or not RelativePath().is_relative(value.strip(), allow_root=True):
            raise SEToolchainCommandInvalidWorkingFolder(
                f"Invalid working_folder: {value!r}.",
                "Must be a relative POSIX path inside the project.",
            )
        return value.strip()

    @field_validator("cost_class", mode="before")
    def validate_cost_class(cls, value: JsonValue) -> CostClass:
        """Check that the cost class is a known one.

        Args:
            value (JsonValue): The raw cost class.

        Returns:
            CostClass: The cost class, light if None.

        Raises:
            SEToolchainCommandInvalidCostClass: If the value is not a cost class.
        """
        if value is None:
            return CostClass.LIGHT
        if isinstance(value, CostClass):
            return value
        if not isinstance(value, str) or value not in {item.value for item in CostClass}:
            raise SEToolchainCommandInvalidCostClass(
                f"Invalid cost_class: {value!r}.",
                "Must be one of heavy or light.",
            )
        return CostClass(value)
