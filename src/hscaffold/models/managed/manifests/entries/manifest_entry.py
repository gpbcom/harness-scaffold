from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.models.managed.managed_files.managed_file import ManagedFile
from hscaffold.models.managed.manifests.entries.exceptions import SEManifestEntryInvalidHash


class ManifestEntry(ManagedFile):
    """One entry of a manifest: a managed file with the hash of its content.

    Attributes:
        HASH_PATTERN (ClassVar[str]): The pattern a hash fully matches, ``sha256:`` and 64 lower-case hex digits.
        hash (str): The hash of the file's content.
    """

    HASH_PATTERN: ClassVar[str] = r"^sha256:[0-9a-f]{64}$"

    hash: str = Field(description="The hash of the file's content, sha256: and 64 lower-case hex digits.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("hash", mode="before")
    def validate_hash(cls, value: JsonValue) -> str:
        """Check that ``hash`` is a well-formed sha256 hash and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped hash.

        Raises:
            SEManifestEntryInvalidHash: If the value is no string or does not fully match the pattern.
        """
        text = value.strip() if isinstance(value, str) else None
        if text is None or re.fullmatch(cls.HASH_PATTERN, text) is None:
            raise SEManifestEntryInvalidHash(
                f"Invalid hash: {value!r}.", "Must be sha256: followed by 64 lower-case hexadecimal digits."
            )
        return text
