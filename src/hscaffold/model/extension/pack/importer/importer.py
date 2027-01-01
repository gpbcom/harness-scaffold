from __future__ import annotations

# Standard library imports
from re import fullmatch
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.pack.importer.exception import (
    SENameImportersInvalidFile,
    SENameImportersInvalidImporters,
    SENameImportersInvalidName,
)


class NameImporters(BaseModel):
    """One public name, with the files that import it.

    Attributes:
        NAME_PATTERN (ClassVar[str]): The shape of a dotted public name.
        name (str): The dotted public name, such as ``package.module.Name``.
        file (str): The relative POSIX path of the file that defines the name.
        importers (List[str]): The relative POSIX paths of the files that import it, sorted.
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

    NAME_PATTERN: ClassVar[str] = r"^[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*)+$"

    name: str = Field(description="The dotted public name, such as package.module.Name.")
    file: str = Field(description="The relative POSIX path of the file that defines the name.")
    importers: List[str] = Field(default=[], description="The relative POSIX paths of the files that import the name.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that the name is a dotted public name.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The stripped name.

        Raises:
            SENameImportersInvalidName: If the value is not a dotted name.
        """
        if not isinstance(value, str) or not fullmatch(cls.NAME_PATTERN, value.strip()):
            raise SENameImportersInvalidName(
                f"Invalid name: {value!r}.",
                "Must be a dotted name, such as package.module.Name.",
            )
        return value.strip()

    @field_validator("file", mode="before")
    def validate_file(cls, value: JsonValue) -> str:
        """Check that the file is a relative POSIX path.

        Args:
            value (JsonValue): The raw file.

        Returns:
            str: The stripped file.

        Raises:
            SENameImportersInvalidFile: If the value is not a relative POSIX path.
        """
        path = value.strip() if isinstance(value, str) else ""
        if not path or "\\" in path or path.startswith(("/", "./")):
            raise SENameImportersInvalidFile(
                f"Invalid file: {value!r}.",
                "Must be a relative POSIX path from the root.",
            )
        return path

    @field_validator("importers", mode="before")
    def validate_importers(cls, value: JsonValue) -> List[str]:
        """Check that the importers are a list of relative POSIX paths.

        Args:
            value (JsonValue): The raw importers.

        Returns:
            List[str]: The stripped paths, sorted and without duplicates, empty if None.

        Raises:
            SENameImportersInvalidImporters: If the value is not such a list.
        """
        if value is None:
            return []
        paths = [item.strip() if isinstance(item, str) else "" for item in value] if isinstance(value, list) else [""]
        if any(not path or "\\" in path or path.startswith("/") for path in paths):
            raise SENameImportersInvalidImporters(
                f"Invalid importers: {value!r}.",
                "Must be a list of relative POSIX paths from the root.",
            )
        return sorted(set(paths))
