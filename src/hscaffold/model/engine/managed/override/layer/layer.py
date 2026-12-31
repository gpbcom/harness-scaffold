from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.managed.override.layer.exception import (
    SEOverrideLayerInvalidHash,
    SEOverrideLayerInvalidPath,
)


class OverrideLayer(BaseModel):
    """One override file merged into a target.

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        HASH_PATTERN (ClassVar[str]): The pattern of a hash.
        DRIVE_PATTERN (ClassVar[str]): The pattern of a path that starts with a drive letter and a colon.
        path (str): The POSIX path of the override file, relative to the scope root.
        hash (str): The sha256 of the override file's bytes.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    HASH_PATTERN: ClassVar[str] = r"^sha256:[0-9a-f]{64}$"
    DRIVE_PATTERN: ClassVar[str] = r"^[A-Za-z]:"

    path: str = Field(description="The POSIX path of the override file, relative to the scope root.")
    hash: str = Field(description="The sha256 of the override file's bytes.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` is relative and cannot leave the scope root, with forward slashes.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path, each backslash read as ``/``.

        Raises:
            SEOverrideLayerInvalidPath: If the value is no string, is empty, is absolute or has a ``..`` segment.
        """
        text = value.strip().replace("\\", "/") if isinstance(value, str) else ""
        if not text or text.startswith("/") or re.match(cls.DRIVE_PATTERN, text) or ".." in text.split("/"):
            raise SEOverrideLayerInvalidPath(
                f"Invalid path: {value!r}.", "Must be a relative path that stays inside the scope root."
            )
        return text

    @field_validator("hash", mode="before")
    def validate_hash(cls, value: JsonValue) -> str:
        """Check that ``hash`` is a sha256 in its written form.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The hash.

        Raises:
            SEOverrideLayerInvalidHash: If the value does not match ``HASH_PATTERN`` in full.
        """
        if not isinstance(value, str) or not re.fullmatch(cls.HASH_PATTERN, value):
            raise SEOverrideLayerInvalidHash(
                f"Invalid hash: {value!r}.", "Must be sha256: and 64 lower-case hexadecimal digits."
            )
        return value
