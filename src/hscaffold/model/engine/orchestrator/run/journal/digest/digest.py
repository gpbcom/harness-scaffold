from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.orchestrator.run.journal.digest.exception import (
    SETaskDigestInvalidDigest,
    SETaskDigestInvalidId,
)
from hscaffold.model.engine.orchestrator.run.journal.task.task import JournalTask


class TaskDigest(BaseModel):
    """The digest of one task of a plan, in plan order.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and validates the defaults.
        id (str): The id of the task in the plan.
        digest (str): The digest of the task as the plan wrote it.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    id: str = Field(description="The id of the task in the plan.")
    digest: str = Field(description="The digest of the task as the plan wrote it.")

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that ``id`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped id.

        Raises:
            SETaskDigestInvalidId: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SETaskDigestInvalidId(f"Invalid id: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("digest", mode="before")
    def validate_digest(cls, value: JsonValue) -> str:
        """Check that ``digest`` is the prefix and lowercase hexadecimal characters, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped digest.

        Raises:
            SETaskDigestInvalidDigest: If the value is no string or has a bad format.
        """
        prefix = JournalTask.DIGEST_PREFIX
        text = value.strip() if isinstance(value, str) else ""
        digits = text[len(prefix) :] if text.startswith(prefix) else ""
        if len(digits) != JournalTask.DIGEST_HEX_LENGTH or not all(char in "0123456789abcdef" for char in digits):
            raise SETaskDigestInvalidDigest(
                f"Invalid digest: {value!r}.",
                f"Must be {prefix!r} followed by {JournalTask.DIGEST_HEX_LENGTH} lowercase hexadecimal characters.",
            )
        return text
