from __future__ import annotations

# Standard library imports
from re import fullmatch
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.pack.relative.path.path import RelativePath
from hscaffold.model.module.adoption.report.backup.exception import (
    SEReportBackupInvalidBackup,
    SEReportBackupInvalidOriginal,
    SEReportBackupInvalidSha256,
)


class ReportBackup(BaseModel):
    """One file the adoption replaced, with the copy that keeps its former content (BR-F2-01).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38), by Python name too.
        SHA256_PATTERN (ClassVar[str]): The shape of a lower-case hexadecimal SHA-256.
        original (str): The replaced file, relative to the project root, with ``/``.
        backup (str): Its copy, relative to the project root, with ``/``.
        sha256 (str): The SHA-256 of the original's bytes, in lower-case hexadecimal.
    """

    SHA256_PATTERN: ClassVar[str] = r"^[0-9a-f]{64}$"

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    original: str = Field(description="The replaced file, relative to the project root, with /.")
    backup: str = Field(description="Its copy, relative to the project root, with /.")
    sha256: str = Field(description="The SHA-256 of the original's bytes, in lower-case hexadecimal.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("original", mode="before")
    def validate_original(cls, value: JsonValue) -> str:
        """Check that ``original`` is a project-relative POSIX path, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEReportBackupInvalidOriginal: If the value is no string or no relative path of a file.
        """
        if not isinstance(value, str) or not RelativePath().is_relative(value, allow_root=False):
            raise SEReportBackupInvalidOriginal(
                f"Invalid original: {value!r}.", "Must be a relative path with / separators and no .. part."
            )
        return value.strip()

    @field_validator("backup", mode="before")
    def validate_backup(cls, value: JsonValue) -> str:
        """Check that ``backup`` is a project-relative POSIX path, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEReportBackupInvalidBackup: If the value is no string or no relative path of a file.
        """
        if not isinstance(value, str) or not RelativePath().is_relative(value, allow_root=False):
            raise SEReportBackupInvalidBackup(
                f"Invalid backup: {value!r}.", "Must be a relative path with / separators and no .. part."
            )
        return value.strip()

    @field_validator("sha256", mode="before")
    def validate_sha256(cls, value: JsonValue) -> str:
        """Check that ``sha256`` is a lower-case hexadecimal SHA-256, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped digest.

        Raises:
            SEReportBackupInvalidSha256: If the value is no string or does not match ``SHA256_PATTERN``.
        """
        if not isinstance(value, str) or not fullmatch(cls.SHA256_PATTERN, value.strip()):
            raise SEReportBackupInvalidSha256(
                f"Invalid sha256: {value!r}.", "Must be 64 lower-case hexadecimal characters."
            )
        return value.strip()
