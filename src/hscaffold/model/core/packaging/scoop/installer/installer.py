from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.packaging.scoop.installer.exception import (
    SEScoopInstallerInvalidExtractDir,
    SEScoopInstallerInvalidHash,
    SEScoopInstallerInvalidUrl,
)


class ScoopInstaller(BaseModel):
    """The archive Scoop downloads for one architecture.

    Attributes:
        HASH (ClassVar[re.Pattern[str]]): Pattern of a lower-case hexadecimal SHA-256.
        model_config (ClassVar[ConfigDict]): Unknown keys are refused and the model cannot be changed.
        url (str): Address of the archive.
        hash (str): SHA-256 of the archive.
        extract_dir (str): Folder of the archive that holds the program.
    """

    HASH: ClassVar[re.Pattern[str]] = re.compile(r"[0-9a-f]{64}")
    model_config: ClassVar[ConfigDict] = ConfigDict(extra="forbid", frozen=True)

    url: str = Field(description="The HTTP address of the archive.")
    hash: str = Field(description="The lower-case hexadecimal SHA-256 of the archive.")
    extract_dir: str = Field(description="The folder of the archive that holds the program.")

    @field_validator("url", mode="before")
    def validate_url(cls, value: JsonValue) -> str:
        """Check that the address is an HTTP one.

        Args:
            value (JsonValue): The raw address.

        Returns:
            str: The address, stripped.

        Raises:
            SEScoopInstallerInvalidUrl: If the value is not an HTTP address.
        """
        if isinstance(value, str):
            text = value.strip()
            if text.startswith(("http://", "https://")):
                return text
        raise SEScoopInstallerInvalidUrl(
            f"Invalid url: {value!r}.",
            "Must be a string starting with http:// or https://.",
        )

    @field_validator("hash", mode="before")
    def validate_hash(cls, value: JsonValue) -> str:
        """Check that the hash is a lower-case SHA-256.

        Args:
            value (JsonValue): The raw hash.

        Returns:
            str: The hash, stripped.

        Raises:
            SEScoopInstallerInvalidHash: If the value is not a SHA-256.
        """
        if isinstance(value, str):
            text = value.strip()
            if cls.HASH.fullmatch(text):
                return text
        raise SEScoopInstallerInvalidHash(
            f"Invalid hash: {value!r}.",
            "Must be 64 lower-case hexadecimal characters.",
        )

    @field_validator("extract_dir", mode="before")
    def validate_extract_dir(cls, value: JsonValue) -> str:
        """Check that the folder is a single folder name.

        Args:
            value (JsonValue): The raw folder name.

        Returns:
            str: The folder name, stripped.

        Raises:
            SEScoopInstallerInvalidExtractDir: If the value is not a folder name.
        """
        if isinstance(value, str):
            text = value.strip()
            if text and "/" not in text and "\\" not in text:
                return text
        raise SEScoopInstallerInvalidExtractDir(
            f"Invalid extract_dir: {value!r}.",
            "Must be a non-empty string with no slash or backslash.",
        )
