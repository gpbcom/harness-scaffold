from __future__ import annotations

# Standard library imports
from typing import Dict, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.models.language_packs.ci_steps.exceptions import (
    SECiStepInvalidArguments,
    SECiStepInvalidName,
    SECiStepInvalidToolVersions,
    SECiStepInvalidWorkingFolder,
)
from hscaffold.models.language_packs.relative_paths.relative_path import RelativePath


class CiStep(BaseModel):
    """A neutral CI step, which a Git host adapter renders.

    Attributes:
        name (str): The step's name.
        arguments (List[str]): The program and its arguments.
        tool_versions (Dict[str, str]): The version of each tool the step needs.
        working_folder (str): The relative folder the step runs in.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    name: str = Field(description="The step's name.")
    arguments: List[str] = Field(description="The program and its arguments.")
    tool_versions: Dict[str, str] = Field(default={}, description="The version of each tool the step needs.")
    working_folder: str = Field(default=".", description="The relative folder the step runs in.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that the name is a non-empty string.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The stripped name.

        Raises:
            SECiStepInvalidName: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SECiStepInvalidName(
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
            SECiStepInvalidArguments: If the value is not such a list.
        """
        if (
            not isinstance(value, (list, tuple))
            or not value
            or not all(isinstance(item, str) and item.strip() for item in value)
        ):
            raise SECiStepInvalidArguments(
                f"Invalid arguments: {value!r}.",
                "Must be a non-empty list of non-empty strings.",
            )
        return [str(item).strip() for item in value]

    @field_validator("tool_versions", mode="before")
    def validate_tool_versions(cls, value: JsonValue) -> Dict[str, str]:
        """Check that the tool versions map non-empty names to non-empty versions.

        Args:
            value (JsonValue): The raw tool versions.

        Returns:
            Dict[str, str]: The stripped tool versions, empty if None.

        Raises:
            SECiStepInvalidToolVersions: If the value is not such a mapping.
        """
        if value is None:
            return {}
        if not isinstance(value, dict) or not all(
            isinstance(key, str) and key.strip() and isinstance(item, str) and item.strip()
            for key, item in value.items()
        ):
            raise SECiStepInvalidToolVersions(
                f"Invalid tool_versions: a {type(value).__name__}.",
                "Must map non-empty tool names to non-empty version strings.",
            )
        return {str(key).strip(): str(item).strip() for key, item in value.items()}

    @field_validator("working_folder", mode="before")
    def validate_working_folder(cls, value: JsonValue) -> str:
        """Check that the working folder is a relative POSIX path.

        Args:
            value (JsonValue): The raw working folder.

        Returns:
            str: The stripped working folder, ``.`` if None.

        Raises:
            SECiStepInvalidWorkingFolder: If the value is not a relative path.
        """
        if value is None:
            return "."
        if not isinstance(value, str) or not RelativePath().is_relative(value.strip(), allow_root=True):
            raise SECiStepInvalidWorkingFolder(
                f"Invalid working_folder: {value!r}.",
                "Must be a relative POSIX path inside the project.",
            )
        return value.strip()
