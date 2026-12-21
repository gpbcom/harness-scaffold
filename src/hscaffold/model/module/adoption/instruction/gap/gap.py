from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.extension.pack.relative.path.path import RelativePath
from hscaffold.model.module.adoption.instruction.gap.enums import InstructionGapReason
from hscaffold.model.module.adoption.instruction.gap.exception import (
    SEInstructionGapInvalidLine,
    SEInstructionGapInvalidPath,
    SEInstructionGapInvalidReadBy,
    SEInstructionGapInvalidReason,
    SEInstructionGapInvalidSizeBytes,
    SEInstructionGapInvalidTarget,
)
from hscaffold.model.module.adoption.rule.secret.secret import SecretText


class InstructionGap(BaseModel):
    """One instruction file not read, or one include not followed.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38), by Python name too.
        LINE_MIN (ClassVar[int]): The first line number of a file.
        SIZE_BYTES_MIN (ClassVar[int]): The smallest size of a file, in bytes.
        path (str): The relative POSIX path of the file not read.
        reason (InstructionGapReason): Why the file was not read or the include not followed.
        read_by (Optional[str]): The id of the adapter that found the file.
        line (Optional[int]): The line of the include.
        target (Optional[str]): The include as written.
        size_bytes (Optional[int]): The size of the file, in bytes.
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

    LINE_MIN: ClassVar[int] = 1
    SIZE_BYTES_MIN: ClassVar[int] = 0

    path: str = Field(description="The relative POSIX path of the file not read.")
    reason: InstructionGapReason = Field(description="Why the file was not read or the include not followed.")
    read_by: Optional[str] = Field(default=None, description="The id of the adapter that found the file.")
    line: Optional[int] = Field(default=None, description="The line of the include.")
    target: Optional[str] = Field(default=None, description="The include as written.")
    size_bytes: Optional[int] = Field(default=None, description="The size of the file, in bytes.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` is a relative path without a secret, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEInstructionGapInvalidPath: If the value is no relative path or holds a secret.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEInstructionGapInvalidPath(f"Invalid path: {value!r}.", "Must be a non-empty string.")
        text = value.strip()
        if not RelativePath().is_relative(text, allow_root=False):
            raise SEInstructionGapInvalidPath(
                f"Invalid path: {text!r}.", "Must be a relative path with / separators and no .. part."
            )
        if SecretText().holds_secret(text):
            raise SEInstructionGapInvalidPath("Invalid path: it holds a secret.", "Remove the secret from the path.")
        return text

    @field_validator("reason", mode="before")
    def validate_reason(cls, value: JsonValue) -> InstructionGapReason:
        """Check that ``reason`` is an instruction gap reason or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            InstructionGapReason: The reason.

        Raises:
            SEInstructionGapInvalidReason: If the value is no instruction gap reason.
        """
        if isinstance(value, InstructionGapReason):
            return value
        allowed = [reason.value for reason in InstructionGapReason]
        if isinstance(value, str) and value.strip() in allowed:
            return InstructionGapReason(value.strip())
        raise SEInstructionGapInvalidReason(f"Invalid reason: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("read_by", mode="before")
    def validate_read_by(cls, value: JsonValue) -> Optional[str]:
        """Check that ``read-by`` is a non-empty text, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: ``None``, or the stripped text.

        Raises:
            SEInstructionGapInvalidReadBy: If the value is no string or is empty.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEInstructionGapInvalidReadBy(f"Invalid read-by: {value!r}.", "Must be a non-empty string or None.")
        return value.strip()

    @field_validator("line", mode="before")
    def validate_line(cls, value: JsonValue) -> Optional[int]:
        """Keep ``None`` and check that any other line number is an integer of ``LINE_MIN`` or more.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[int]: ``None``, or the line number.

        Raises:
            SEInstructionGapInvalidLine: If the value is neither ``None`` nor an integer of ``LINE_MIN`` or more.
        """
        if value is None:
            return None
        if isinstance(value, int) and not isinstance(value, bool) and value >= cls.LINE_MIN:
            return value
        raise SEInstructionGapInvalidLine(
            f"Invalid line: {value!r}.", f"Must be an integer of {cls.LINE_MIN} or more, or None."
        )

    @field_validator("target", mode="before")
    def validate_target(cls, value: JsonValue) -> Optional[str]:
        """Check that ``target`` is a non-empty text without a secret, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: ``None``, or the stripped text.

        Raises:
            SEInstructionGapInvalidTarget: If the value is no string, is empty or holds a secret.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEInstructionGapInvalidTarget(f"Invalid target: {value!r}.", "Must be a non-empty string or None.")
        text = value.strip()
        if SecretText().holds_secret(text) or SecretText().holds_secret(text.lstrip("@")):
            raise SEInstructionGapInvalidTarget(
                "Invalid target: it holds a secret.", "Remove the secret from the text."
            )
        return text

    @field_validator("size_bytes", mode="before")
    def validate_size_bytes(cls, value: JsonValue) -> Optional[int]:
        """Keep ``None`` and check that any other size is an integer of ``SIZE_BYTES_MIN`` or more.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[int]: ``None``, or the size.

        Raises:
            SEInstructionGapInvalidSizeBytes: If the value is neither ``None`` nor an integer of the minimum or more.
        """
        if value is None:
            return None
        if isinstance(value, int) and not isinstance(value, bool) and value >= cls.SIZE_BYTES_MIN:
            return value
        raise SEInstructionGapInvalidSizeBytes(
            f"Invalid size-bytes: {value!r}.", f"Must be an integer of {cls.SIZE_BYTES_MIN} or more, or None."
        )

    @model_validator(mode="after")
    def validate_gap(self) -> InstructionGap:  # noqa: N804
        """Check that the reason has the fields it needs.

        Returns:
            InstructionGap: The gap, unchanged.

        Raises:
            SEInstructionGapInvalidLine: If an include gap has no ``line``.
            SEInstructionGapInvalidTarget: If an include gap has no ``target``.
            SEInstructionGapInvalidSizeBytes: If a too large gap has no ``size-bytes``.
        """
        if self.reason in (InstructionGapReason.MISSING_INCLUDE, InstructionGapReason.OUTSIDE_PROJECT):
            if self.line is None:
                raise SEInstructionGapInvalidLine(
                    "Invalid line: there is none.", f"A {self.reason.value} gap needs a line."
                )
            if self.target is None:
                raise SEInstructionGapInvalidTarget(
                    "Invalid target: there is none.", f"A {self.reason.value} gap needs a target."
                )
        if self.reason == InstructionGapReason.TOO_LARGE and self.size_bytes is None:
            raise SEInstructionGapInvalidSizeBytes(
                "Invalid size-bytes: there is none.", "A too-large gap needs a size-bytes."
            )
        return self
