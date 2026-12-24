from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.packaging.homebrew.archive.exception import (
    SEHomebrewArchiveInvalidName,
    SEHomebrewArchiveInvalidPlatform,
    SEHomebrewArchiveInvalidSha256,
)


class HomebrewArchive(BaseModel):
    """One archive of a release that the Homebrew formula downloads.

    Attributes:
        PLATFORM (ClassVar[re.Pattern[str]]): Pattern of a platform, without whitespace.
        NAME (ClassVar[re.Pattern[str]]): Pattern of an archive name, without a folder.
        SHA256 (ClassVar[re.Pattern[str]]): Pattern of a lower-case SHA-256 sum.
        model_config (ClassVar[ConfigDict]): Unknown keys are refused and the model cannot be changed.
        platform (str): Platform of the archive.
        name (str): File name of the archive.
        sha256 (str): Sum of the archive.
    """

    PLATFORM: ClassVar[re.Pattern[str]] = re.compile(r"\S+")
    NAME: ClassVar[re.Pattern[str]] = re.compile(r"[^/\\]*\.tar\.gz")
    SHA256: ClassVar[re.Pattern[str]] = re.compile(r"[0-9a-f]{64}")
    model_config: ClassVar[ConfigDict] = ConfigDict(extra="forbid", frozen=True)

    platform: str = Field(description="The platform of the archive.")
    name: str = Field(description="The file name of the archive.")
    sha256: str = Field(description="The lower-case SHA-256 sum of the archive.")

    @field_validator("platform", mode="before")
    def validate_platform(cls, value: JsonValue) -> str:
        """Check that the platform holds no whitespace.

        Args:
            value (JsonValue): The raw platform.

        Returns:
            str: The platform, stripped.

        Raises:
            SEHomebrewArchiveInvalidPlatform: If the value is not a platform.
        """
        if isinstance(value, str):
            text = value.strip()
            if cls.PLATFORM.fullmatch(text):
                return text
        raise SEHomebrewArchiveInvalidPlatform(
            f"Invalid platform: {value!r}.",
            "Must be a word without whitespace.",
        )

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that the name is a ``.tar.gz`` file name.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The name, stripped.

        Raises:
            SEHomebrewArchiveInvalidName: If the value is not an archive name.
        """
        if isinstance(value, str):
            text = value.strip()
            if cls.NAME.fullmatch(text):
                return text
        raise SEHomebrewArchiveInvalidName(
            f"Invalid name: {value!r}.",
            "Must be a file name ending in .tar.gz.",
        )

    @field_validator("sha256", mode="before")
    def validate_sha256(cls, value: JsonValue) -> str:
        """Check that the sum is 64 lower-case hexadecimal digits.

        Args:
            value (JsonValue): The raw sha256.

        Returns:
            str: The sum, stripped.

        Raises:
            SEHomebrewArchiveInvalidSha256: If the value is not a SHA-256 sum.
        """
        if isinstance(value, str):
            text = value.strip()
            if cls.SHA256.fullmatch(text):
                return text
        raise SEHomebrewArchiveInvalidSha256(
            f"Invalid sha256: {value!r}.",
            "Must be 64 lower-case hexadecimal digits.",
        )
