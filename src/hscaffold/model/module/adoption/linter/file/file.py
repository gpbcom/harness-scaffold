from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.pack.relative.path.path import RelativePath
from hscaffold.model.module.adoption.linter.file.enums import UnreadFileReason
from hscaffold.model.module.adoption.linter.file.exception import (
    SEUnreadFileInvalidMessage,
    SEUnreadFileInvalidPath,
    SEUnreadFileInvalidReadBy,
    SEUnreadFileInvalidReason,
)
from hscaffold.model.module.adoption.rule.secret.secret import SecretText


class UnreadFile(BaseModel):
    """A configuration file the linter step found and did not read (UC-F2-03).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38), by Python name too.
        path (str): The file's path relative to the project root, with ``/``.
        read_by (str): The id of the pack that found the file.
        reason (UnreadFileReason): Why the file was not read.
        message (str): The pack's cause, naming the file and, when unparsable, the line, without any secret.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    path: str = Field(description="The relative path of the file, with /.")
    read_by: str = Field(description="The id of the pack that found the file.")
    reason: UnreadFileReason = Field(description="Why the file was not read.")
    message: str = Field(description="The pack's cause, naming the file and, when unparsable, the line.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` is a relative POSIX path of one file, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEUnreadFileInvalidPath: If the value is no string or no relative path of a file.
        """
        if not isinstance(value, str) or not RelativePath().is_relative(value.strip(), allow_root=False):
            raise SEUnreadFileInvalidPath(
                f"Invalid path: {value!r}.", "Must be a relative path with / separators and no .. part."
            )
        return value.strip()

    @field_validator("read_by", mode="before")
    def validate_read_by(cls, value: JsonValue) -> str:
        """Check that ``read-by`` is a non-empty text, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEUnreadFileInvalidReadBy: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEUnreadFileInvalidReadBy(f"Invalid read-by: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("reason", mode="before")
    def validate_reason(cls, value: JsonValue) -> UnreadFileReason:
        """Check that ``reason`` is an unread file reason or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            UnreadFileReason: The reason.

        Raises:
            SEUnreadFileInvalidReason: If the value is no unread file reason.
        """
        if isinstance(value, UnreadFileReason):
            return value
        allowed = [reason.value for reason in UnreadFileReason]
        if isinstance(value, str) and value.strip() in allowed:
            return UnreadFileReason(value.strip())
        raise SEUnreadFileInvalidReason(f"Invalid reason: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("message", mode="before")
    def validate_message(cls, value: JsonValue) -> str:
        """Check that ``message`` is a non-empty text without a secret, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped message.

        Raises:
            SEUnreadFileInvalidMessage: If the value is no string, is empty or holds a secret.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEUnreadFileInvalidMessage(f"Invalid message: {value!r}.", "Must be a non-empty string.")
        text = value.strip()
        if SecretText().holds_secret(text):
            raise SEUnreadFileInvalidMessage("Invalid message: it holds a secret.", "Remove the secret from the text.")
        return text
