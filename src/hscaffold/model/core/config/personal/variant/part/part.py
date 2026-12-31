from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.core.config.personal.variant.enums import VariantPartKind
from hscaffold.model.core.config.personal.variant.part.exception import (
    SEVariantPartInvalidHash,
    SEVariantPartInvalidKind,
    SEVariantPartInvalidName,
    SEVariantPartInvalidVersion,
    SEVariantPartMissingHash,
    SEVariantPartMissingVersion,
)


class VariantPart(BaseModel):
    """One part of a personal variant: an override, a rule or a workflow pack (REQ-T01-14, REQ-T06-27).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and validates the defaults.
        HASH_PATTERN (ClassVar[str]): The regular expression a hash matches in full.
        UNSAFE_NAME (ClassVar[re.Pattern[str]]): What a name never holds: an absolute or home path, a drive
            letter, a backslash or a ``..`` segment.
        kind (VariantPartKind): What the part is.
        name (str): The pack's name, the override's path below the overrides folder with ``/``, or the rule's ID.
        version (Optional[str]): The version of the workflow pack, ``None`` for any other part.
        hash (Optional[str]): ``sha256:<hex>`` of the file, ``None`` only for an installed workflow pack.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    HASH_PATTERN: ClassVar[str] = r"^sha256:[0-9a-f]{64}$"
    UNSAFE_NAME: ClassVar[re.Pattern[str]] = re.compile(r"^/|^~|^[A-Za-z]:|\\|(^|/)\.\.(/|$)")

    kind: VariantPartKind = Field(description="What the part is.")
    name: str = Field(description="The pack's name, the override's relative path or the rule's ID.")
    version: Optional[str] = Field(default=None, description="The version of the workflow pack.")
    hash: Optional[str] = Field(default=None, description="The sha256 of the file, as sha256:<hex>.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> VariantPartKind:
        """Check that the kind is one of ``VariantPartKind``.

        Args:
            value (JsonValue): The raw kind.

        Returns:
            VariantPartKind: The kind.

        Raises:
            SEVariantPartInvalidKind: If the value is not valid.
        """
        kinds = ", ".join(kind.value for kind in VariantPartKind)
        if not isinstance(value, str) or value.strip() not in list(VariantPartKind):
            raise SEVariantPartInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {kinds}.")
        return VariantPartKind(value.strip())

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that the name is a non-empty string that names no place outside its folder.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The stripped name.

        Raises:
            SEVariantPartInvalidName: If the value is not valid.

        Notes:
            - **The message never quotes the value**, which may be an absolute path of the person's machine.
        """
        if not isinstance(value, str) or not value.strip() or cls.UNSAFE_NAME.search(value.strip()):
            raise SEVariantPartInvalidName(
                "Invalid name: not the name of a part.",
                "Must be a pack name, a rule ID or a relative path with / and no .. segment.",
            )
        return value.strip()

    @field_validator("version", mode="before")
    def validate_version(cls, value: JsonValue) -> Optional[str]:
        """Check that the version is ``None`` or a non-empty string.

        Args:
            value (JsonValue): The raw version.

        Returns:
            Optional[str]: ``None``, or the stripped version.

        Raises:
            SEVariantPartInvalidVersion: If the value is not valid.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEVariantPartInvalidVersion(f"Invalid version: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("hash", mode="before")
    def validate_hash(cls, value: JsonValue) -> Optional[str]:
        """Check that the hash is ``None`` or ``sha256:<hex>``.

        Args:
            value (JsonValue): The raw hash.

        Returns:
            Optional[str]: ``None``, or the stripped hash.

        Raises:
            SEVariantPartInvalidHash: If the value is not valid.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not re.fullmatch(cls.HASH_PATTERN, value.strip()):
            raise SEVariantPartInvalidHash(
                f"Invalid hash: {value!r}.", "Must be sha256: followed by 64 lower-case hexadecimal digits."
            )
        return value.strip()

    @model_validator(mode="after")
    def validate_part(self) -> VariantPart:  # noqa: N804
        """Check that the version and the hash suit the kind.

        Returns:
            VariantPart: The part.

        Raises:
            SEVariantPartMissingVersion: If a workflow pack has no version.
            SEVariantPartMissingHash: If an override or a rule has no hash.
            SEVariantPartInvalidVersion: If an override or a rule has a version.
        """
        match self.kind:
            case VariantPartKind.WORKFLOW:
                if self.version is None:
                    raise SEVariantPartMissingVersion(
                        f"The workflow part {self.name!r} has no version.", "Give the version of the pack."
                    )
            case VariantPartKind.OVERRIDE | VariantPartKind.RULE:
                if self.hash is None:
                    raise SEVariantPartMissingHash(
                        f"The {self.kind.value} part {self.name!r} has no hash.", "Give the hash of its file."
                    )
                if self.version is not None:
                    raise SEVariantPartInvalidVersion(
                        f"The {self.kind.value} part {self.name!r} has a version.",
                        "Give a version to a workflow part only.",
                    )
        return self
