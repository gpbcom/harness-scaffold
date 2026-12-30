from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional, Tuple

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.engine.managed.manifest.entry.entry import ManifestEntry
from hscaffold.model.engine.managed.manifest.exception import (
    SEManifestDuplicatePath,
    SEManifestInvalidEngineVersion,
    SEManifestInvalidFiles,
    SEManifestInvalidManifestVersion,
    SEManifestInvalidRoot,
    SEManifestInvalidScope,
)


class Manifest(BaseModel):
    """The manifest of the managed files of one scope.

    Attributes:
        SUPPORTED_VERSIONS (ClassVar[Tuple[int, ...]]): The manifest versions the engine reads.
        CURRENT_VERSION (ClassVar[int]): The manifest version the engine writes.
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        manifest_version (int): The version of the manifest format.
        engine_version (str): The version of the engine that wrote the manifest.
        scope (AiToolScope): The scope the manifest covers.
        root (str): The root folder the paths are relative to.
        files (List[ManifestEntry]): The managed files, each with its hash.
    """

    SUPPORTED_VERSIONS: ClassVar[Tuple[int, ...]] = (1,)
    CURRENT_VERSION: ClassVar[int] = 1

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=False,
        serialize_by_alias=True,
    )

    manifest_version: int = Field(description="The version of the manifest format.")
    engine_version: str = Field(description="The version of the engine that wrote the manifest.")
    scope: AiToolScope = Field(description="The scope the manifest covers, project or global.")
    root: str = Field(description="The root folder the paths are relative to.")
    files: List[ManifestEntry] = Field(description="The managed files, each with its hash.")

    @field_validator("manifest_version", mode="before")
    def validate_manifest_version(cls, value: JsonValue) -> int:
        """Check that ``manifest_version`` is a supported version.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The version.

        Raises:
            SEManifestInvalidManifestVersion: If the value is no integer or is not supported.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value not in cls.SUPPORTED_VERSIONS:
            supported = ", ".join(str(version) for version in cls.SUPPORTED_VERSIONS)
            raise SEManifestInvalidManifestVersion(
                f"Invalid manifest-version: {value!r}.", f"Must be one of {supported}."
            )
        return value

    @field_validator("engine_version", mode="before")
    def validate_engine_version(cls, value: JsonValue) -> str:
        """Check that ``engine_version`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped version.

        Raises:
            SEManifestInvalidEngineVersion: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEManifestInvalidEngineVersion(f"Invalid engine-version: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("scope", mode="before")
    def validate_scope(cls, value: JsonValue) -> AiToolScope:
        """Check that ``scope`` is a scope or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            AiToolScope: The scope.

        Raises:
            SEManifestInvalidScope: If the value is no scope.
        """
        if isinstance(value, AiToolScope):
            return value
        allowed = [scope.value for scope in AiToolScope]
        if isinstance(value, str) and value in allowed:
            return AiToolScope(value)
        raise SEManifestInvalidScope(f"Invalid scope: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("root", mode="before")
    def validate_root(cls, value: JsonValue) -> str:
        """Check that ``root`` is a non-empty string without backslash and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped root.

        Raises:
            SEManifestInvalidRoot: If the value is no string, is empty or holds a backslash.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text or "\\" in text:
            raise SEManifestInvalidRoot(f"Invalid root: {value!r}.", "Must be a non-empty string with no backslash.")
        return text

    @field_validator("files", mode="before")
    def validate_files(cls, value: JsonValue) -> JsonValue:
        """Check that ``files`` is a list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, unchanged.

        Raises:
            SEManifestInvalidFiles: If the value is no list.
        """
        if not isinstance(value, list):
            raise SEManifestInvalidFiles(f"Invalid files: {value!r}.", "Must be a list of entries.")
        return value

    @model_validator(mode="after")
    def validate_unique_paths(self) -> Manifest:  # noqa: N804
        """Check that no two entries share one path.

        Returns:
            Manifest: The manifest, unchanged.

        Raises:
            SEManifestDuplicatePath: If two entries have the same ``path``.
        """
        seen = set()
        for item in self.files:
            if item.path in seen:
                raise SEManifestDuplicatePath(
                    f"Invalid files[].path: {item.path!r} is listed twice.", "Must list each path once."
                )
            seen.add(item.path)
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def engine_files(self) -> List[ManifestEntry]:
        """List the entries the engine owns.

        Returns:
            List[ManifestEntry]: The engine-owned entries, in manifest order.
        """
        return [item for item in self.files if not item.is_team_owned]

    @property
    def team_files(self) -> List[ManifestEntry]:
        """List the entries the team owns.

        Returns:
            List[ManifestEntry]: The team-owned entries, in manifest order.
        """
        return [item for item in self.files if item.is_team_owned]

    def entry(self, path: str) -> Optional[ManifestEntry]:
        """Find the entry of one path.

        Args:
            path (str): The path to look for.

        Returns:
            Optional[ManifestEntry]: The entry whose path equals ``path`` exactly, or ``None``.
        """
        for item in self.files:
            if item.path == path:
                return item
        return None

    def is_managed(self, path: str) -> bool:
        """Tell whether a path is listed in the manifest.

        Args:
            path (str): The path to look for.

        Returns:
            bool: ``True`` only when an entry's path equals ``path`` exactly.
        """
        return self.entry(path) is not None

    def is_team_owned(self, path: str) -> bool:
        """Tell whether a path is listed as a file of the team's.

        Args:
            path (str): The path to look for.

        Returns:
            bool: ``True`` only when the entry whose path equals ``path`` exactly is team-owned.
        """
        item = self.entry(path)
        return item is not None and item.is_team_owned
