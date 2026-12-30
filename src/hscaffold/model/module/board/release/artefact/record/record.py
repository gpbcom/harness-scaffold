from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.core.config.release.enums import ArtefactKind
from hscaffold.model.extension.pack.relative.path.path import RelativePath
from hscaffold.model.module.board.release.artefact.record.enums import ArtefactState
from hscaffold.model.module.board.release.artefact.record.exception import (
    SEReleaseArtefactRecordInvalidAddress,
    SEReleaseArtefactRecordInvalidFile,
    SEReleaseArtefactRecordInvalidKind,
    SEReleaseArtefactRecordInvalidName,
    SEReleaseArtefactRecordInvalidPublishTo,
    SEReleaseArtefactRecordInvalidSha256,
    SEReleaseArtefactRecordInvalidState,
)


class ReleaseArtefactRecord(BaseModel):
    """One built file of a release's artefact (E-F6-03, BR-F6-11).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and reads kebab-case aliases and field names.
        SHA256_PATTERN (ClassVar[str]): The shape of a SHA-256 digest, 64 lower-case hexadecimal characters.
        REQUIRED (ClassVar[Dict[str, str]]): The fields that have no default, with their alias.
        name (str): The name of the artefact the file belongs to.
        kind (ArtefactKind): The kind of the artefact.
        file (str): The relative POSIX path of the file.
        sha256 (str): The SHA-256 digest of the file, in lower case.
        publish_to (Optional[str]): Where the artefact is to be published, if anywhere.
        address (Optional[str]): Where the file is attached or published, if it is.
        state (ArtefactState): Where the file stands.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=False,
    )

    SHA256_PATTERN: ClassVar[str] = r"[0-9a-f]{64}"
    REQUIRED: ClassVar[Dict[str, str]] = {"name": "name", "kind": "kind", "file": "file", "sha256": "sha256"}

    name: str = Field(description="The name of the artefact the file belongs to.")
    kind: ArtefactKind = Field(description="The kind of the artefact.")
    file: str = Field(description="The relative POSIX path of the file.")
    sha256: str = Field(description="The SHA-256 digest of the file, in lower case.")
    publish_to: Optional[str] = Field(default=None, description="Where the artefact is to be published.")
    address: Optional[str] = Field(default=None, description="Where the file is attached or published.")
    state: ArtefactState = Field(default=ArtefactState.BUILT, description="Where the file stands.")

    @model_validator(mode="before")
    def validate_required(cls, data: JsonValue) -> JsonValue:
        """Give a missing required field the value ``None``, so that its own validator refuses it.

        Args:
            data (JsonValue): The raw input.

        Returns:
            JsonValue: The input, with each missing required field set to ``None``.
        """
        if not isinstance(data, dict):
            return data
        missing = {name: None for name, alias in cls.REQUIRED.items() if name not in data and alias not in data}
        return {**missing, **data}

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that ``name`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEReleaseArtefactRecordInvalidName: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEReleaseArtefactRecordInvalidName(f"Invalid name: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> ArtefactKind:
        """Check that ``kind`` is an ``ArtefactKind`` or its exact value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ArtefactKind: The kind.

        Raises:
            SEReleaseArtefactRecordInvalidKind: If the value is neither an ``ArtefactKind`` nor one of its values.
        """
        if isinstance(value, ArtefactKind):
            return value
        if isinstance(value, str) and value in {member.value for member in ArtefactKind}:
            return ArtefactKind(value)
        raise SEReleaseArtefactRecordInvalidKind(
            f"Invalid kind: {value!r}.",
            f"Must be one of: {', '.join(member.value for member in ArtefactKind)}.",
        )

    @field_validator("file", mode="before")
    def validate_file(cls, value: JsonValue) -> str:
        """Check that ``file`` is a relative POSIX path of a file and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEReleaseArtefactRecordInvalidFile: If the value is no string, is empty, is the root or is not relative.
        """
        if not isinstance(value, str) or not RelativePath().is_relative(value, allow_root=False):
            raise SEReleaseArtefactRecordInvalidFile(
                f"Invalid file: {value!r}.", "Must be a relative POSIX path of a file."
            )
        return value.strip()

    @field_validator("sha256", mode="before")
    def validate_sha256(cls, value: JsonValue) -> str:
        """Check that ``sha256`` is a SHA-256 digest, stripped and lower-cased.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The digest in lower case.

        Raises:
            SEReleaseArtefactRecordInvalidSha256: If the value is no string or is not 64 hexadecimal characters.
        """
        text = value.strip().lower() if isinstance(value, str) else ""
        if not re.fullmatch(cls.SHA256_PATTERN, text):
            raise SEReleaseArtefactRecordInvalidSha256(
                f"Invalid sha256: {value!r}.", "Must be 64 hexadecimal characters."
            )
        return text

    @field_validator("publish_to", mode="before")
    def validate_publish_to(cls, value: JsonValue) -> Optional[str]:
        """Check that ``publish_to`` is ``None`` or a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEReleaseArtefactRecordInvalidPublishTo: If the value is no string or is empty.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEReleaseArtefactRecordInvalidPublishTo(
                f"Invalid publish_to: {value!r}.", "Must be a non-empty string."
            )
        return text

    @field_validator("address", mode="before")
    def validate_address(cls, value: JsonValue) -> Optional[str]:
        """Check that ``address`` is ``None`` or a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEReleaseArtefactRecordInvalidAddress: If the value is no string or is empty.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEReleaseArtefactRecordInvalidAddress(f"Invalid address: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("state", mode="before")
    def validate_state(cls, value: JsonValue) -> ArtefactState:
        """Check that ``state`` is an ``ArtefactState`` or its exact value, ``None`` becoming ``BUILT``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ArtefactState: The state.

        Raises:
            SEReleaseArtefactRecordInvalidState: If the value is neither an ``ArtefactState`` nor one of its values.
        """
        if value is None:
            return ArtefactState.BUILT
        if isinstance(value, ArtefactState):
            return value
        if isinstance(value, str) and value in {member.value for member in ArtefactState}:
            return ArtefactState(value)
        raise SEReleaseArtefactRecordInvalidState(
            f"Invalid state: {value!r}.",
            f"Must be one of: {', '.join(member.value for member in ArtefactState)}.",
        )
