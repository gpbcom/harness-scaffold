from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.managed.manifest.key.exception import (
    SEManagedKeyInvalidHash,
    SEManagedKeyInvalidKey,
)


class ManagedKey(BaseModel):
    """One key the harness writes in a key-managed file, with the hash of its value.

    Attributes:
        HASH_PATTERN (ClassVar[str]): The pattern a hash fully matches, ``sha256:`` and 64 lower-case hex digits.
        key (str): The dotted key, a list item written ``<path>[<canonical JSON of the item>]``.
        hash (str): The hash of the key's value.
    """

    HASH_PATTERN: ClassVar[str] = r"^sha256:[0-9a-f]{64}$"

    model_config = ConfigDict(extra="forbid", frozen=True)

    key: str = Field(description="The dotted key, a list item written <path>[<canonical JSON of the item>].")
    hash: str = Field(description="The hash of the key's value, sha256: and 64 lower-case hex digits.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("key", mode="before")
    def validate_key(cls, value: JsonValue) -> str:
        """Check that ``key`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped key.

        Raises:
            SEManagedKeyInvalidKey: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEManagedKeyInvalidKey(f"Invalid key: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("hash", mode="before")
    def validate_hash(cls, value: JsonValue) -> str:
        """Check that ``hash`` is a well-formed sha256 hash and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped hash.

        Raises:
            SEManagedKeyInvalidHash: If the value is no string or does not fully match the pattern.
        """
        text = value.strip() if isinstance(value, str) else None
        if text is None or re.fullmatch(cls.HASH_PATTERN, text) is None:
            raise SEManagedKeyInvalidHash(
                f"Invalid hash: {value!r}.", "Must be sha256: followed by 64 lower-case hexadecimal digits."
            )
        return text
