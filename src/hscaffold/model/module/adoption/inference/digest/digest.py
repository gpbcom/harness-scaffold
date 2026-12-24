from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.adoption.inference.digest.exception import (
    SEFileDigestInvalidPath,
    SEFileDigestInvalidSha256,
)


class FileDigest(BaseModel):
    """The hash of one file of the project, as the folder check of the inference step takes it (BR-F2-06).

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        SHA256_PATTERN (ClassVar[str]): 64 lowercase hex characters.
        path (str): The file's path relative to the project root, with ``/``.
        sha256 (str): The sha256 hex digest of the file.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    SHA256_PATTERN: ClassVar[str] = r"[0-9a-f]{64}"

    path: str = Field(description="The file's path relative to the project root.")
    sha256: str = Field(description="The sha256 hex digest of the file.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` is a relative POSIX path, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEFileDigestInvalidPath: If the value is no string, is empty, is absolute or holds a backslash.

        Notes:
            - A name such as ``~$report.docx`` or ``a:b`` is a legal file of a project, so it is accepted.
        """
        path = value.strip() if isinstance(value, str) else ""
        if not path or path.startswith("/") or "\\" in path:
            raise SEFileDigestInvalidPath(f"Invalid path: {value!r}.", "Must be a relative POSIX path.")
        return path

    @field_validator("sha256", mode="before")
    def validate_sha256(cls, value: JsonValue) -> str:
        """Check that ``sha256`` is 64 lowercase hex characters, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped digest.

        Raises:
            SEFileDigestInvalidSha256: If the value is no string of 64 lowercase hex characters.
        """
        if not isinstance(value, str) or not re.fullmatch(cls.SHA256_PATTERN, value.strip()):
            raise SEFileDigestInvalidSha256(f"Invalid sha256: {value!r}.", "Must be 64 lowercase hex characters.")
        return value.strip()
