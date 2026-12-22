from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.spec.generation.ledger.entry.exception import (
    SEGenerationEntryInvalidDigest,
    SEGenerationEntryInvalidItemId,
    SEGenerationEntryInvalidPath,
    SEGenerationEntryInvalidSpecId,
)


class GenerationEntry(BaseModel):
    """The page made for one item.

    Attributes:
        DIGEST_LENGTH (int): The length of a SHA-256 in hexadecimal.
        DIGEST_CHARS (str): The characters of a lower-case hexadecimal digest.
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        item_id (str): The id of the item the page was made for.
        spec_id (str): The ID of the page, such as ``D3`` or ``Q1``.
        path (str): The posix path of the page, relative to the project root.
        digest (Optional[str]): The item digest the page was last accepted for, ``None`` until a reviewer accepted it.
    """

    DIGEST_LENGTH: ClassVar[int] = 64
    DIGEST_CHARS: ClassVar[str] = "0123456789abcdef"

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    item_id: str = Field(description="The id of the item the page was made for.")
    spec_id: str = Field(description="The ID of the page, such as D3 or Q1.")
    path: str = Field(description="The posix path of the page, relative to the project root.")
    digest: Optional[str] = Field(
        default=None, description="The item digest the page was last accepted for, None until accepted."
    )

    @field_validator("item_id", mode="before")
    def validate_item_id(cls, value: JsonValue) -> str:
        """Check that ``item_id`` is a non-empty string without whitespace and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEGenerationEntryInvalidItemId: If the value is no string, is empty or holds a space.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text or any(char.isspace() for char in text):
            raise SEGenerationEntryInvalidItemId(
                f"Invalid item_id: {value!r}.", "Must be a non-empty string without whitespace."
            )
        return text

    @field_validator("spec_id", mode="before")
    def validate_spec_id(cls, value: JsonValue) -> str:
        """Check that ``spec_id`` is a non-empty string without whitespace and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEGenerationEntryInvalidSpecId: If the value is no string, is empty or holds a space.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text or any(char.isspace() for char in text):
            raise SEGenerationEntryInvalidSpecId(
                f"Invalid spec_id: {value!r}.", "Must be a non-empty string without whitespace."
            )
        return text

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` is a relative posix path and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEGenerationEntryInvalidPath: If the value is no string, is empty, absolute,
                has a backslash or a drive letter, or has an empty, ``.`` or ``..`` segment.
        """
        text = value.strip() if isinstance(value, str) else ""
        segments = text.split("/")
        if (
            not text
            or text.startswith("/")
            or "\\" in text
            or text[1:2] == ":"
            or any(segment in ("", ".", "..") for segment in segments)
        ):
            raise SEGenerationEntryInvalidPath(
                f"Invalid path: {value!r}.",
                "Must be a posix path relative to the project root, without a drive, empty, . or .. segment.",
            )
        return text

    @field_validator("digest", mode="before")
    def validate_digest(cls, value: JsonValue) -> Optional[str]:
        """Check that ``digest`` is a SHA-256 in lower-case hexadecimal, strip it, and keep ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped digest, or ``None``.

        Raises:
            SEGenerationEntryInvalidDigest: If the value is no string of 64 lower-case hexadecimal characters.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if len(text) != cls.DIGEST_LENGTH or any(char not in cls.DIGEST_CHARS for char in text):
            raise SEGenerationEntryInvalidDigest(
                f"Invalid digest: {value!r}.", "Must be 64 lower-case hexadecimal characters."
            )
        return text
