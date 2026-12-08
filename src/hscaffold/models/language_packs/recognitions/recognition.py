from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.models.language_packs.recognitions.exceptions import (
    SEPackRecognitionInvalidFolders,
    SEPackRecognitionInvalidPackageManager,
)
from hscaffold.models.language_packs.relative_paths.relative_path import RelativePath


class PackRecognition(BaseModel):
    """What a language pack recognised in a project folder.

    Attributes:
        folders (List[str]): The relative POSIX folders holding the language's code, ``.`` being the root.
        package_manager (Optional[str]): The package manager recognised, if any.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    folders: List[str] = Field(description="The relative POSIX folders holding the language's code.")
    package_manager: Optional[str] = Field(default=None, description="The package manager recognised, if any.")

    @field_validator("folders", mode="before")
    def validate_folders(cls, value: JsonValue) -> List[str]:
        """Check that the folders are a non-empty list of distinct relative POSIX paths.

        Args:
            value (JsonValue): The raw folders.

        Returns:
            List[str]: The stripped folders.

        Raises:
            SEPackRecognitionInvalidFolders: If the value is not a non-empty list of distinct relative paths.
        """
        if not isinstance(value, (list, tuple)) or not value:
            raise SEPackRecognitionInvalidFolders(
                f"Invalid folders: {value!r}.",
                "Must be a non-empty list of relative paths.",
            )
        folders: List[str] = []
        for item in value:
            if not isinstance(item, str) or not RelativePath().is_relative(item, allow_root=True):
                raise SEPackRecognitionInvalidFolders(
                    f"Invalid folders: {value!r}.",
                    "Must hold only relative POSIX paths.",
                )
            if item.strip() in folders:
                raise SEPackRecognitionInvalidFolders(
                    f"Invalid folders: {value!r}.",
                    "Must hold each folder once.",
                )
            folders.append(item.strip())
        return folders

    @field_validator("package_manager", mode="before")
    def validate_package_manager(cls, value: JsonValue) -> Optional[str]:
        """Check that the package manager, when given, is a non-empty string.

        Args:
            value (JsonValue): The raw package manager.

        Returns:
            Optional[str]: The stripped package manager, or None.

        Raises:
            SEPackRecognitionInvalidPackageManager: If the value is not a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEPackRecognitionInvalidPackageManager(
                f"Invalid package_manager: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()
