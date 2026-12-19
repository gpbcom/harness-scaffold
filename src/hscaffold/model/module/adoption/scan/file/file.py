from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.pack.relative.path.path import RelativePath
from hscaffold.model.module.adoption.scan.file.exception import (
    SEFileFindingInvalidFileCount,
    SEFileFindingInvalidFoundBy,
    SEFileFindingInvalidPath,
)


class FileFinding(BaseModel):
    """One file or folder the scan found.

    Attributes:
        FILE_COUNT_MIN (ClassVar[int]): The least number of files a finding stands for.
        path (str): The relative POSIX path, ending with ``/`` for a folder.
        file_count (int): The number of files the path stands for.
        found_by (Optional[str]): The registered name of the adapter that named it.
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

    FILE_COUNT_MIN: ClassVar[int] = 1

    path: str = Field(description="The relative POSIX path, ending with / for a folder.")
    file_count: int = Field(default=1, description="The number of files the path stands for.")
    found_by: Optional[str] = Field(default=None, description="The registered name of the adapter that named it.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` is a relative POSIX path and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEFileFindingInvalidPath: If the value is not a relative POSIX path.
        """
        if not isinstance(value, str) or not RelativePath().is_relative(value, allow_root=False):
            raise SEFileFindingInvalidPath("Invalid path.", "Must be a relative path with / separators and no .. part.")
        return value.strip()

    @field_validator("file_count", mode="before")
    def validate_file_count(cls, value: JsonValue) -> int:
        """Turn ``None`` into the default and check that ``file_count`` is a whole number of at least the minimum.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The count.

        Raises:
            SEFileFindingInvalidFileCount: If the value is no integer or is below the minimum.
        """
        if value is None:
            return 1
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.FILE_COUNT_MIN:
            raise SEFileFindingInvalidFileCount(
                "Invalid file-count.",
                f"Must be a whole number of at least {cls.FILE_COUNT_MIN}.",
            )
        return value

    @field_validator("found_by", mode="before")
    def validate_found_by(cls, value: JsonValue) -> Optional[str]:
        """Keep ``None`` and check that any other ``found_by`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped name.

        Raises:
            SEFileFindingInvalidFoundBy: If the value is not a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEFileFindingInvalidFoundBy("Invalid found-by.", "Must be a non-empty string.")
        return value.strip()
