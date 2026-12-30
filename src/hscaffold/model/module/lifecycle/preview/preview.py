from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator

# First-party imports
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.module.lifecycle.change.change import FileChange
from hscaffold.model.module.lifecycle.change.enums import ChangeKind
from hscaffold.model.module.lifecycle.preview.exception import (
    SEChangePreviewDuplicatePath,
    SEChangePreviewInvalidChanges,
    SEChangePreviewInvalidEngineFrom,
    SEChangePreviewInvalidEngineTo,
    SEChangePreviewInvalidManifest,
    SEChangePreviewInvalidOverridesKept,
    SEChangePreviewInvalidScope,
)


class ChangePreview(BaseModel):
    """The changes an upgrade or an uninstall shows before it writes.

    Attributes:
        scope (AiToolScope): The scope the changes apply to.
        manifest (str): The manifest path relative to the scope root.
        engine_from (Optional[str]): The engine version of the manifest before.
        engine_to (Optional[str]): The engine version now.
        changes (List[FileChange]): The file changes, sorted by path.
        overrides_kept (int): The number of overrides that stay in place.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    scope: AiToolScope = Field(description="The scope the changes apply to.")
    manifest: str = Field(description="The manifest path relative to the scope root.")
    engine_from: Optional[str] = Field(default=None, description="The engine version of the manifest before.")
    engine_to: Optional[str] = Field(default=None, description="The engine version now.")
    changes: List[FileChange] = Field(default_factory=list, description="The file changes, sorted by path.")
    overrides_kept: int = Field(default=0, description="The number of overrides that stay in place.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("scope", mode="before")
    def validate_scope(cls, value: JsonValue) -> AiToolScope:
        """Check that ``scope`` is a scope or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            AiToolScope: The scope.

        Raises:
            SEChangePreviewInvalidScope: If the value is no scope.
        """
        if isinstance(value, AiToolScope):
            return value
        allowed = [scope.value for scope in AiToolScope]
        if isinstance(value, str) and value.strip() in allowed:
            return AiToolScope(value.strip())
        raise SEChangePreviewInvalidScope(f"Invalid scope: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("manifest", mode="before")
    def validate_manifest(cls, value: JsonValue) -> str:
        """Check that ``manifest`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped manifest path.

        Raises:
            SEChangePreviewInvalidManifest: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEChangePreviewInvalidManifest(f"Invalid manifest: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("engine_from", mode="before")
    def validate_engine_from(cls, value: JsonValue) -> Optional[str]:
        """Keep ``None`` and check that any other ``engine_from`` is a non-empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: ``None``, or the stripped version.

        Raises:
            SEChangePreviewInvalidEngineFrom: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEChangePreviewInvalidEngineFrom(
                f"Invalid engine_from: {value!r}.", "Must be a non-empty string or None."
            )
        return value.strip()

    @field_validator("engine_to", mode="before")
    def validate_engine_to(cls, value: JsonValue) -> Optional[str]:
        """Keep ``None`` and check that any other ``engine_to`` is a non-empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: ``None``, or the stripped version.

        Raises:
            SEChangePreviewInvalidEngineTo: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEChangePreviewInvalidEngineTo(
                f"Invalid engine_to: {value!r}.", "Must be a non-empty string or None."
            )
        return value.strip()

    @field_validator("changes", mode="before")
    def validate_changes(cls, value: JsonValue) -> List[FileChange]:
        """Check that ``changes`` holds file changes, sort them by path and refuse duplicates.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[FileChange]: The changes sorted by path, ``[]`` for ``None``.

        Raises:
            SEChangePreviewInvalidChanges: If the value is no list or an item is no file change.
            SEChangePreviewDuplicatePath: If two changes share one path.
        """
        if value is None:
            return []
        message = "Must be a list of file changes."
        if not isinstance(value, list):
            raise SEChangePreviewInvalidChanges(f"Invalid changes: {value!r}.", message)
        changes: List[FileChange] = []
        for item in value:
            if isinstance(item, FileChange):
                changes.append(item)
            elif isinstance(item, dict):
                try:
                    changes.append(FileChange.model_validate(item))
                except ValidationError as error:
                    raise SEChangePreviewInvalidChanges(f"Invalid changes: {item!r}.", message) from error
            else:
                raise SEChangePreviewInvalidChanges(f"Invalid changes: {item!r}.", message)
        paths = [change.path for change in changes]
        for path in sorted(set(paths)):
            if paths.count(path) > 1:
                raise SEChangePreviewDuplicatePath(f"Invalid changes: {path!r} appears twice.", "Each path once.")
        return sorted(changes, key=lambda change: change.path)

    @field_validator("overrides_kept", mode="before")
    def validate_overrides_kept(cls, value: JsonValue) -> int:
        """Check that ``overrides_kept`` is an integer of at least zero.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The count.

        Raises:
            SEChangePreviewInvalidOverridesKept: If the value is no integer, a bool or negative.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise SEChangePreviewInvalidOverridesKept(
                f"Invalid overrides_kept: {value!r}.", "Must be an integer of 0 or more."
            )
        return value

    @property
    def pending(self) -> List[FileChange]:
        """List the changes that will be written, in path order.

        Returns:
            List[FileChange]: The changes of kind added, changed or removed.
        """
        kinds = (ChangeKind.ADDED, ChangeKind.CHANGED, ChangeKind.REMOVED)
        return [change for change in self.changes if change.kind in kinds]

    @property
    def drifted(self) -> List[FileChange]:
        """List the changes of files edited by hand, in path order.

        Returns:
            List[FileChange]: The changes of kind drifted.
        """
        return [change for change in self.changes if change.kind == ChangeKind.DRIFTED]

    @property
    def kept(self) -> List[FileChange]:
        """List the changes of files the team owns and the engine leaves as they are, in path order.

        Returns:
            List[FileChange]: The changes of kind kept.
        """
        return [change for change in self.changes if change.kind == ChangeKind.KEPT]

    @property
    def orphans(self) -> List[FileChange]:
        """List the changes of files no longer generated, in path order.

        Returns:
            List[FileChange]: The changes of kind orphan.
        """
        return [change for change in self.changes if change.kind == ChangeKind.ORPHAN]

    @property
    def unchanged_count(self) -> int:
        """Count the files that already hold the expected content.

        Returns:
            int: The number of changes of kind unchanged.
        """
        return len([change for change in self.changes if change.kind == ChangeKind.UNCHANGED])

    @property
    def is_up_to_date(self) -> bool:
        """Tell whether nothing is pending and nothing has drifted.

        Returns:
            bool: True when ``pending`` and ``drifted`` are both empty.
        """
        return not self.pending and not self.drifted
