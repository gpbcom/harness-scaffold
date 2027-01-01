from __future__ import annotations

# Standard library imports
from typing import Dict, List, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_serializer, field_validator

# First-party imports
from hscaffold.model.core.entry.text.exception import SEInvalidTextEntryException
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.extension.pack.ci.step.exception import (
    SECiStepInvalidArguments,
    SECiStepInvalidName,
    SECiStepInvalidToolVersions,
    SECiStepInvalidWorkingFolder,
)
from hscaffold.model.extension.pack.relative.path.path import RelativePath


class CiStep(BaseModel):
    """A neutral CI step, which a Git host adapter renders.

    Attributes:
        name (str): The step's name.
        arguments (List[str]): The program and its arguments.
        tool_versions (List[TextEntry]): The version of each tool the step needs, dumped as tool to version.
        working_folder (str): The relative folder the step runs in.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    name: str = Field(description="The step's name.")
    arguments: List[str] = Field(description="The program and its arguments.")
    tool_versions: List[TextEntry] = Field(default=[], description="The version of each tool the step needs.")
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
    def validate_tool_versions(cls, value: Union[JsonValue, List[TextEntry]]) -> List[TextEntry]:
        """Read the tool versions from a mapping of tool to version or from a list of entries.

        Args:
            value (Union[JsonValue, List[TextEntry]]): The raw tool versions.

        Returns:
            List[TextEntry]: The stripped tool versions in their order, empty if None.

        Raises:
            SECiStepInvalidToolVersions: If the value is no mapping or list, holds a blank name or version, or names
                a tool twice.
        """
        if value is None:
            return []
        refusal = SECiStepInvalidToolVersions(
            f"Invalid tool_versions: a {type(value).__name__}.",  # noqa: E501
            "Must map non-empty tool names to non-empty version strings.",
        )
        items: List[Union[JsonValue, TextEntry]] = []
        if isinstance(value, dict):
            items.extend({"key": tool, "value": version} for tool, version in value.items())
        elif isinstance(value, list):
            items.extend(value)
        else:
            raise refusal
        try:
            entries = [TextEntry.model_validate(item) for item in items]
        except (SEInvalidTextEntryException, ValidationError) as error:
            raise refusal from error
        if not all(entry.key.strip() and entry.value.strip() for entry in entries):
            raise refusal
        versions = [TextEntry(key=entry.key.strip(), value=entry.value.strip()) for entry in entries]
        if len({entry.key for entry in versions}) != len(versions):
            raise refusal
        return versions

    @field_serializer("tool_versions")
    def serialize_tool_versions(self, tool_versions: List[TextEntry]) -> Dict[str, str]:
        """Write the tool versions back as the mapping of tool to version.

        Args:
            tool_versions (List[TextEntry]): The tool versions of the step.

        Returns:
            Dict[str, str]: The version of each tool, in the list's order.
        """
        return {entry.key: entry.value for entry in tool_versions}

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
