from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List, Optional, Sequence

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.spec.screenshot.manifest.entry.entry import ScreenshotEntry
from hscaffold.model.module.spec.screenshot.manifest.exception import (
    SEScreenshotManifestInvalidEntries,
    SEScreenshotManifestInvalidVersion,
)


class ScreenshotManifest(BaseModel):
    """The whole ``gui-manifest.json``.

    Attributes:
        VERSION_MIN (ClassVar[int]): The least value of ``version``.
        model_config (ConfigDict): Forbids extra keys, freezes the model, and reads and writes the keys in kebab-case.
        version (int): The version of the manifest format.
        entries (List[ScreenshotEntry]): The rows, each path once, sorted by path.
    """

    VERSION_MIN: ClassVar[int] = 1

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        populate_by_name=True,
    )

    version: int = Field(default=1, description="The version of the manifest format.")
    entries: List[ScreenshotEntry] = Field(default_factory=list, description="The rows, sorted by path.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("version", mode="before")
    def validate_version(cls, value: JsonValue) -> int:
        """Check that ``version`` is a whole number of at least ``VERSION_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The number, or ``1`` when the value is ``None``.

        Raises:
            SEScreenshotManifestInvalidVersion: If the value is no whole number, is a bool or is too small.
        """
        if value is None:
            return 1
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.VERSION_MIN:
            raise SEScreenshotManifestInvalidVersion(
                f"Invalid version: {value!r}.", f"Must be a whole number of at least {cls.VERSION_MIN}."
            )
        return value

    @field_validator("entries", mode="before")
    def validate_entries(cls, value: JsonValue) -> List[ScreenshotEntry]:
        """Check that ``entries`` is a list of entries with distinct paths, and sort it by path.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[ScreenshotEntry]: The entries sorted by path, or an empty list when the value is ``None``.

        Raises:
            SEScreenshotManifestInvalidEntries: If the value is no list or two entries share a path.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)):
            raise SEScreenshotManifestInvalidEntries(f"Invalid entries: {value!r}.", "Must be a list of entries.")
        entries = [
            item if isinstance(item, ScreenshotEntry) else ScreenshotEntry.model_validate(item) for item in value
        ]
        paths = [entry.path for entry in entries]
        if len(set(paths)) != len(paths):
            raise SEScreenshotManifestInvalidEntries(
                "Invalid entries: a path is listed twice.", "Must list each path once."
            )
        return sorted(entries, key=lambda entry: entry.path)

    def entry(self, path: str) -> Optional[ScreenshotEntry]:
        """Find the entry of a path.

        Args:
            path (str): The relative path of the PNG file.

        Returns:
            Optional[ScreenshotEntry]: The entry, or ``None`` when the path is not listed.
        """
        for entry in self.entries:
            if entry.path == path:
                return entry
        return None

    def with_entries(self, entries: Sequence[ScreenshotEntry]) -> ScreenshotManifest:
        """Build a manifest where the given entries replace the ones with the same path.

        Args:
            entries (Sequence[ScreenshotEntry]): The entries to add or replace.

        Returns:
            ScreenshotManifest: A new manifest, the other entries kept, sorted by path.
        """
        merged: Dict[str, ScreenshotEntry] = {entry.path: entry for entry in self.entries}
        merged.update({entry.path: entry for entry in entries})
        return ScreenshotManifest.model_validate({"version": self.version, "entries": list(merged.values())})
