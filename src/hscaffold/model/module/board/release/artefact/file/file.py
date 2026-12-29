from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.pack.relative.path.path import RelativePath
from hscaffold.model.module.board.release.artefact.file.exception import (
    SEArtefactFileInvalidArtefact,
    SEArtefactFileInvalidPath,
    SEArtefactFileInvalidSha256,
)


class ArtefactFile(BaseModel):
    """One built file of a release's artefact, with its SHA-256 checksum (REQ-T02-07, BR-F6-11).

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        SHA256_PATTERN (ClassVar[str]): The shape of a SHA-256 digest, 64 lower-case hexadecimal characters.
        artefact (str): The name of the artefact the file belongs to.
        path (str): The relative POSIX path of the file.
        sha256 (str): The SHA-256 digest of the file, in lower case.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    SHA256_PATTERN: ClassVar[str] = r"[0-9a-f]{64}"

    artefact: str = Field(description="The name of the artefact the file belongs to.")
    path: str = Field(description="The relative POSIX path of the file.")
    sha256: str = Field(description="The SHA-256 digest of the file, in lower case.")

    @field_validator("artefact", mode="before")
    def validate_artefact(cls, value: JsonValue) -> str:
        """Check that ``artefact`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEArtefactFileInvalidArtefact: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEArtefactFileInvalidArtefact(f"Invalid artefact: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` is a relative POSIX path of a file and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEArtefactFileInvalidPath: If the value is no string, is empty, is the root or is not relative.
        """
        if not isinstance(value, str) or not RelativePath().is_relative(value, allow_root=False):
            raise SEArtefactFileInvalidPath(f"Invalid path: {value!r}.", "Must be a relative POSIX path of a file.")
        return value.strip()

    @field_validator("sha256", mode="before")
    def validate_sha256(cls, value: JsonValue) -> str:
        """Check that ``sha256`` is a SHA-256 digest, stripped and lower-cased.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The digest in lower case.

        Raises:
            SEArtefactFileInvalidSha256: If the value is no string or is not 64 hexadecimal characters.
        """
        text = value.strip().lower() if isinstance(value, str) else ""
        if not re.fullmatch(cls.SHA256_PATTERN, text):
            raise SEArtefactFileInvalidSha256(f"Invalid sha256: {value!r}.", "Must be 64 hexadecimal characters.")
        return text
