from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Optional, Tuple

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.engine.orchestrator.run.shaping.enums import ShapingInputKind
from hscaffold.model.engine.orchestrator.run.shaping.input.exception import (
    SEShapingInputInvalidHash,
    SEShapingInputInvalidKind,
    SEShapingInputInvalidName,
    SEShapingInputInvalidPath,
    SEShapingInputInvalidVersion,
    SEShapingInputMissingName,
)


class ShapingInput(BaseModel):
    """One input that shaped the agent of a step, named and hashed, never its content.

    Attributes:
        NOT_KNOWN (ClassVar[str]): What the key reads for a part that is not known.
        HASH_PATTERN (ClassVar[str]): The regular expression of a hash.
        PACK_KINDS (ClassVar[Tuple[ShapingInputKind, ...]]): The kinds identified by a name and a version.
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        kind (ShapingInputKind): The kind of input.
        name (Optional[str]): The name of a pack or a catalogue.
        version (Optional[str]): The version of the input.
        hash (Optional[str]): The hash of the input's content, None when not known.
        path (Optional[str]): The POSIX path of an override or a personal variant.
    """

    NOT_KNOWN: ClassVar[str] = "not known"
    HASH_PATTERN: ClassVar[str] = r"^sha256:[0-9a-f]{64}$"
    PACK_KINDS: ClassVar[Tuple[ShapingInputKind, ...]] = (
        ShapingInputKind.WORKFLOW_PACK,
        ShapingInputKind.AGENT_PACK,
        ShapingInputKind.CATALOGUE,
    )

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=False,
        serialize_by_alias=True,
    )

    kind: ShapingInputKind = Field(description="The kind of input.")
    name: Optional[str] = Field(default=None, description="The name of a pack or a catalogue.")
    version: Optional[str] = Field(default=None, description="The version of the input.")
    hash: Optional[str] = Field(default=None, description="The hash of the content, None when not known.")
    path: Optional[str] = Field(default=None, description="The POSIX path of an override or a personal variant.")

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: Optional[JsonValue]) -> ShapingInputKind:
        """Check that the kind is a known one.

        Args:
            value (Optional[JsonValue]): The raw kind.

        Returns:
            ShapingInputKind: The kind.

        Raises:
            SEShapingInputInvalidKind: If the value names no kind.
        """
        if not isinstance(value, str) or value not in [kind.value for kind in ShapingInputKind]:
            raise SEShapingInputInvalidKind(
                f"Invalid kind: {value!r}.",
                f"Must be one of {', '.join(kind.value for kind in ShapingInputKind)}.",
            )
        return ShapingInputKind(value)

    @field_validator("name", mode="before")
    def validate_name(cls, value: Optional[JsonValue]) -> Optional[str]:
        """Check that the name is None or a non-empty string.

        Args:
            value (Optional[JsonValue]): The raw name.

        Returns:
            Optional[str]: The stripped name, or None.

        Raises:
            SEShapingInputInvalidName: If the value is not valid.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEShapingInputInvalidName(f"Invalid name: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("version", mode="before")
    def validate_version(cls, value: Optional[JsonValue]) -> Optional[str]:
        """Check that the version is None or a non-empty string.

        Args:
            value (Optional[JsonValue]): The raw version.

        Returns:
            Optional[str]: The stripped version, or None.

        Raises:
            SEShapingInputInvalidVersion: If the value is not valid.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEShapingInputInvalidVersion(f"Invalid version: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("hash", mode="before")
    def validate_hash(cls, value: Optional[JsonValue]) -> Optional[str]:
        """Check that the hash is None or a SHA-256 hash with its prefix.

        Args:
            value (Optional[JsonValue]): The raw hash.

        Returns:
            Optional[str]: The hash, or None when not known.

        Raises:
            SEShapingInputInvalidHash: If the value is not valid.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not re.fullmatch(cls.HASH_PATTERN, value):
            raise SEShapingInputInvalidHash(
                f"Invalid hash: {value!r}.",
                "Must be sha256: followed by 64 lower-case hexadecimal digits.",
            )
        return value

    @field_validator("path", mode="before")
    def validate_path(cls, value: Optional[JsonValue]) -> Optional[str]:
        """Check that the path is None or a non-empty POSIX path.

        Args:
            value (Optional[JsonValue]): The raw path.

        Returns:
            Optional[str]: The stripped path, or None.

        Raises:
            SEShapingInputInvalidPath: If the value is not valid.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip() or "\\" in value:
            raise SEShapingInputInvalidPath(f"Invalid path: {value!r}.", "Must be a non-empty POSIX path.")
        return value.strip()

    @model_validator(mode="after")
    def validate_name_of_pack(self) -> ShapingInput:  # noqa: N804
        """Check that a pack or a catalogue has a name.

        Returns:
            ShapingInput: This input.

        Raises:
            SEShapingInputMissingName: If a pack or a catalogue has no name.
        """
        if self.kind in self.PACK_KINDS and self.name is None:
            raise SEShapingInputMissingName(f"Missing name for the kind {self.kind.value}.", "Give the input a name.")
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def key(self) -> str:
        """Return the text that identifies this input.

        Returns:
            str: The name, version and hash of a pack or catalogue, else the path and hash, unknown parts
            reading ``NOT_KNOWN``.
        """
        if self.kind in self.PACK_KINDS:
            return f"{self.name}@{self.version or self.NOT_KNOWN} {self.hash or self.NOT_KNOWN}"
        return f"{self.path or self.NOT_KNOWN} {self.hash or self.NOT_KNOWN}"
