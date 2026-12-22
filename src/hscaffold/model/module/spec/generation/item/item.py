from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.spec.generation.item.enums import GenerationPageKind
from hscaffold.model.module.spec.generation.item.exception import (
    SEGenerationItemInvalidDigest,
    SEGenerationItemInvalidItemId,
    SEGenerationItemInvalidKind,
    SEGenerationItemInvalidTitle,
    SEGenerationItemInvalidTopicId,
)


class GenerationItem(BaseModel):
    """One page the interview record asks for.

    Attributes:
        DIGEST_LENGTH (int): The length of a SHA-256 in hexadecimal.
        DIGEST_CHARS (str): The characters of a lower-case hexadecimal digest.
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        item_id (str): An answer id such as ``TT-02.1`` for a decision, a topic id such as ``TT-05`` for a question.
        topic_id (str): The id of the topic the page comes from.
        kind (GenerationPageKind): The kind of the page.
        title (str): The title of the page.
        digest (str): The SHA-256 of what the record says about the item.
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

    item_id: str = Field(description="The answer id of a decision, or the topic id of a question.")
    topic_id: str = Field(description="The id of the topic the page comes from.")
    kind: GenerationPageKind = Field(description="The kind of the page.")
    title: str = Field(description="The title of the page.")
    digest: str = Field(description="The SHA-256 of what the record says about the item.")

    @field_validator("item_id", mode="before")
    def validate_item_id(cls, value: JsonValue) -> str:
        """Check that ``item_id`` is a non-empty string without whitespace and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEGenerationItemInvalidItemId: If the value is no string, is empty or holds a space.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text or any(char.isspace() for char in text):
            raise SEGenerationItemInvalidItemId(
                f"Invalid item_id: {value!r}.", "Must be a non-empty string without whitespace."
            )
        return text

    @field_validator("topic_id", mode="before")
    def validate_topic_id(cls, value: JsonValue) -> str:
        """Check that ``topic_id`` is a non-empty string without whitespace or dot and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEGenerationItemInvalidTopicId: If the value is no string, is empty, holds a space or a dot.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text or any(char.isspace() for char in text) or "." in text:
            raise SEGenerationItemInvalidTopicId(
                f"Invalid topic_id: {value!r}.", "Must be a non-empty string without whitespace or dot."
            )
        return text

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> GenerationPageKind:
        """Check that ``kind`` is a GenerationPageKind or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            GenerationPageKind: The member.

        Raises:
            SEGenerationItemInvalidKind: If the value is no GenerationPageKind.
        """
        if isinstance(value, GenerationPageKind):
            return value
        allowed = [member.value for member in GenerationPageKind]
        text = value.strip() if isinstance(value, str) else None
        if text in allowed:
            return GenerationPageKind(text)
        raise SEGenerationItemInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("title", mode="before")
    def validate_title(cls, value: JsonValue) -> str:
        """Check that ``title`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEGenerationItemInvalidTitle: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEGenerationItemInvalidTitle(f"Invalid title: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("digest", mode="before")
    def validate_digest(cls, value: JsonValue) -> str:
        """Check that ``digest`` is a SHA-256 in lower-case hexadecimal, strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped digest.

        Raises:
            SEGenerationItemInvalidDigest: If the value is no string of 64 lower-case hexadecimal characters.
        """
        text = value.strip() if isinstance(value, str) else ""
        if len(text) != cls.DIGEST_LENGTH or any(char not in cls.DIGEST_CHARS for char in text):
            raise SEGenerationItemInvalidDigest(
                f"Invalid digest: {value!r}.", "Must be 64 lower-case hexadecimal characters."
            )
        return text
