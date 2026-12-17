from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.manifest.exception import (
    SEPackManifestInvalidEngine,
    SEPackManifestInvalidKind,
    SEPackManifestInvalidName,
)
from hscaffold.model.extension.registry.source.range.exception import SEEngineRangeInvalidText
from hscaffold.model.extension.registry.source.range.range import EngineRange


class PackManifest(BaseModel):
    """The pack's own manifest, the file at the root of its Git repository.

    Attributes:
        FILE_NAME (ClassVar[str]): The name of the manifest file.
        NAME_PATTERN (ClassVar[str]): The pattern of a pack name, kebab-case.
        kind (PackKind): The kind of content the pack holds.
        name (str): The pack's name, in kebab-case.
        engine (str): The range of engine versions the pack runs on, as ``EngineRange`` normalises it.
    """

    FILE_NAME: ClassVar[str] = "hscaffold-pack.yaml"
    NAME_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$"

    model_config = ConfigDict(extra="forbid", frozen=True)

    kind: PackKind = Field(description="The kind of content the pack holds.")
    name: str = Field(description="The pack's name, in kebab-case.")
    engine: str = Field(description="The range of engine versions the pack runs on, such as >=0.4,<0.6.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> PackKind:
        """Check that ``kind`` is a pack kind or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            PackKind: The kind.

        Raises:
            SEPackManifestInvalidKind: If the value is no kind.
        """
        if isinstance(value, PackKind):
            return value
        allowed: List[str] = [kind.value for kind in PackKind]
        if isinstance(value, str) and value in allowed:
            return PackKind(value)
        raise SEPackManifestInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that ``name`` is kebab-case and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEPackManifestInvalidName: If the value is no string or is not kebab-case.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.match(cls.NAME_PATTERN, text):
            raise SEPackManifestInvalidName(
                f"Invalid name: {value!r}.", "Must be lower-case words of letters and digits joined by hyphens."
            )
        return text

    @field_validator("engine", mode="before")
    def validate_engine(cls, value: JsonValue) -> str:
        """Check that ``engine`` is an engine range and normalise it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The range text, as ``EngineRange`` normalises it.

        Raises:
            SEPackManifestInvalidEngine: If the value is not a valid engine range.
        """
        try:
            return EngineRange.model_validate({"text": value}).text
        except SEEngineRangeInvalidText as error:
            raise SEPackManifestInvalidEngine(
                f"Invalid engine: {value!r}.", "Must be an engine range, as in >=0.4,<0.6."
            ) from error

    def engine_range(self) -> EngineRange:
        """Return the engine range of the manifest.

        Returns:
            EngineRange: The range of ``engine``.
        """
        return EngineRange(text=self.engine)
