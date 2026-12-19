from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.pack.relative.path.path import RelativePath
from hscaffold.model.module.adoption.scan.language.exception import (
    SELanguageFindingInvalidConfigFiles,
    SELanguageFindingInvalidFolders,
    SELanguageFindingInvalidId,
    SELanguageFindingInvalidName,
    SELanguageFindingInvalidPackageManager,
)


class LanguageFinding(BaseModel):
    """One language the scan found, with its folders and its package manager.

    Attributes:
        id (str): The language's id.
        name (str): The language's display name.
        folders (List[str]): The relative POSIX folders where it is used, ``.`` allowed.
        package_manager (Optional[str]): The package manager it uses.
        config_files (List[str]): The relative POSIX paths of its configuration files.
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

    id: str = Field(description="The language's id.")
    name: str = Field(description="The language's display name.")
    folders: List[str] = Field(description="The relative POSIX folders where it is used, . allowed.")
    package_manager: Optional[str] = Field(default=None, description="The package manager it uses.")
    config_files: List[str] = Field(default=[], description="The relative POSIX paths of its configuration files.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that ``id`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped id.

        Raises:
            SELanguageFindingInvalidId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SELanguageFindingInvalidId("Invalid id.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that ``name`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SELanguageFindingInvalidName: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SELanguageFindingInvalidName("Invalid name.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("folders", mode="before")
    def validate_folders(cls, value: JsonValue) -> List[str]:
        """Check that ``folders`` is a list of relative POSIX paths and strip each.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped paths.

        Raises:
            SELanguageFindingInvalidFolders: If the value is not a list of relative paths, or is empty.
        """
        if not isinstance(value, list):
            raise SELanguageFindingInvalidFolders(
                "Invalid folders.", "Must be a list of relative paths with / separators."
            )
        if not value:
            raise SELanguageFindingInvalidFolders("Invalid folders.", "Must hold at least one path.")
        paths: List[str] = []
        for item in value:
            if not isinstance(item, str) or not RelativePath().is_relative(item, allow_root=True):
                raise SELanguageFindingInvalidFolders(
                    "Invalid folders.", "Must hold relative paths with / separators and no .. part."
                )
            paths.append(item.strip())
        return paths

    @field_validator("package_manager", mode="before")
    def validate_package_manager(cls, value: JsonValue) -> Optional[str]:
        """Keep ``None`` and check that any other ``package_manager`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped package manager.

        Raises:
            SELanguageFindingInvalidPackageManager: If the value is not a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SELanguageFindingInvalidPackageManager("Invalid package-manager.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("config_files", mode="before")
    def validate_config_files(cls, value: JsonValue) -> List[str]:
        """Check that ``config_files`` is a list of relative POSIX paths and strip each.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped paths.

        Raises:
            SELanguageFindingInvalidConfigFiles: If the value is not a list of relative paths.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SELanguageFindingInvalidConfigFiles(
                "Invalid config-files.", "Must be a list of relative paths with / separators."
            )
        paths: List[str] = []
        for item in value:
            if not isinstance(item, str) or not RelativePath().is_relative(item, allow_root=False):
                raise SELanguageFindingInvalidConfigFiles(
                    "Invalid config-files.", "Must hold relative paths with / separators and no .. part."
                )
            paths.append(item.strip())
        return paths
