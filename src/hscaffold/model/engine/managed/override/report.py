from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional, Union

# Third-party imports
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    JsonValue,
    ValidationError,
    field_serializer,
    field_validator,
    model_validator,
)

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.engine.managed.override.exception import (
    SEInvalidOverrideReportException,
    SEOverrideReportInvalidApplied,
    SEOverrideReportInvalidLayers,
    SEOverrideReportInvalidMerged,
    SEOverrideReportInvalidOrphans,
    SEOverrideReportInvalidSkipped,
)
from hscaffold.model.engine.managed.override.layer.layer import OverrideLayer
from hscaffold.model.engine.managed.override.target.target import OverrideTarget


class OverrideReport(BaseModel):
    """The outcome of merging the overrides in one generation.

    Attributes:
        merged (List[TextEntry]): The text to write for each target path, plain or merged.
        applied (List[str]): The targets whose override was merged.
        skipped (List[TextEntry]): Each target path whose render was skipped, with the problem.
        orphans (List[str]): The override paths that no generated target matches.
        layers (List[OverrideTarget]): For each target, the override files merged into it in order, the company's
            first, then the project's.

    Notes:
        - ``merged``, ``skipped`` and ``layers`` are sorted by path and dumped as mappings of the path.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    merged: List[TextEntry] = Field(default_factory=list, description="The text to write for each target path.")
    applied: List[str] = Field(default_factory=list, description="The targets whose override was merged.")
    skipped: List[TextEntry] = Field(
        default_factory=list, description="Each target path whose render was skipped, with the problem."
    )
    orphans: List[str] = Field(default_factory=list, description="The override paths that no target matches.")
    layers: List[OverrideTarget] = Field(
        default_factory=list, description="For each target, the override files merged into it, in order."
    )

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("merged", mode="before")
    def validate_merged(cls, value: Union[JsonValue, List[TextEntry]]) -> List[TextEntry]:
        """Check that ``merged`` maps non-empty strings to strings and sort it by key.

        Args:
            value (Union[JsonValue, List[TextEntry]]): The mapping, or a list of ``TextEntry`` or of their mappings.

        Returns:
            List[TextEntry]: The entries sorted by key, ``[]`` for ``None``.

        Raises:
            SEOverrideReportInvalidMerged: If it is no mapping or list, an entry is invalid or a key is given twice.
        """
        if value is None:
            return []
        message = "Must be a dict of non-empty strings to strings."
        mapping: Dict[str, JsonValue] = {}
        if isinstance(value, list):
            try:
                entries = [TextEntry.model_validate(entry) for entry in value]
            except (SEInvalidModelException, ValidationError) as error:
                raise SEOverrideReportInvalidMerged(f"Invalid merged: {value!r}.", message) from error
            mapping = {entry.key: entry.value for entry in entries}
            if len(mapping) != len(entries):
                raise SEOverrideReportInvalidMerged(f"Invalid merged: {value!r}.", "Must give each key once.")
        elif isinstance(value, dict):
            mapping.update(value)
        else:
            raise SEOverrideReportInvalidMerged(f"Invalid merged: {value!r}.", message)
        for key, item in mapping.items():
            if not isinstance(key, str) or not key or not isinstance(item, str):
                raise SEOverrideReportInvalidMerged(f"Invalid merged: {value!r}.", message)
        return [TextEntry(key=key, value=str(mapping[key])) for key in sorted(mapping)]

    @field_validator("applied", mode="before")
    def validate_applied(cls, value: JsonValue) -> List[str]:
        """Check that ``applied`` is a list of non-empty strings, sorted and without duplicates.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The sorted items, without duplicates, ``[]`` for ``None``.

        Raises:
            SEOverrideReportInvalidApplied: If the value is no list or an item is no non-empty string.
        """
        if value is None:
            return []
        message = "Must be a list of non-empty strings."
        if not isinstance(value, list):
            raise SEOverrideReportInvalidApplied(f"Invalid applied: {value!r}.", message)
        for item in value:
            if not isinstance(item, str) or not item:
                raise SEOverrideReportInvalidApplied(f"Invalid applied: {value!r}.", message)
        return sorted({str(item) for item in value})

    @field_validator("skipped", mode="before")
    def validate_skipped(cls, value: Union[JsonValue, List[TextEntry]]) -> List[TextEntry]:
        """Check that ``skipped`` maps non-empty strings to non-empty strings and sort it by key.

        Args:
            value (Union[JsonValue, List[TextEntry]]): The mapping, or a list of ``TextEntry`` or of their mappings.

        Returns:
            List[TextEntry]: The entries sorted by key, ``[]`` for ``None``.

        Raises:
            SEOverrideReportInvalidSkipped: If it is no mapping or list, an entry is invalid or a key is given twice.
        """
        if value is None:
            return []
        message = "Must be a dict of non-empty strings to non-empty strings."
        mapping: Dict[str, JsonValue] = {}
        if isinstance(value, list):
            try:
                entries = [TextEntry.model_validate(entry) for entry in value]
            except (SEInvalidModelException, ValidationError) as error:
                raise SEOverrideReportInvalidSkipped(f"Invalid skipped: {value!r}.", message) from error
            mapping = {entry.key: entry.value for entry in entries}
            if len(mapping) != len(entries):
                raise SEOverrideReportInvalidSkipped(f"Invalid skipped: {value!r}.", "Must give each key once.")
        elif isinstance(value, dict):
            mapping.update(value)
        else:
            raise SEOverrideReportInvalidSkipped(f"Invalid skipped: {value!r}.", message)
        for key, item in mapping.items():
            if not isinstance(key, str) or not key or not isinstance(item, str) or not item:
                raise SEOverrideReportInvalidSkipped(f"Invalid skipped: {value!r}.", message)
        return [TextEntry(key=key, value=str(mapping[key])) for key in sorted(mapping)]

    @field_validator("orphans", mode="before")
    def validate_orphans(cls, value: JsonValue) -> List[str]:
        """Check that ``orphans`` is a list of non-empty strings, sorted and without duplicates.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The sorted items, without duplicates, ``[]`` for ``None``.

        Raises:
            SEOverrideReportInvalidOrphans: If the value is no list or an item is no non-empty string.
        """
        if value is None:
            return []
        message = "Must be a list of non-empty strings."
        if not isinstance(value, list):
            raise SEOverrideReportInvalidOrphans(f"Invalid orphans: {value!r}.", message)
        for item in value:
            if not isinstance(item, str) or not item:
                raise SEOverrideReportInvalidOrphans(f"Invalid orphans: {value!r}.", message)
        return sorted({str(item) for item in value})

    @field_validator("layers", mode="before")
    def validate_layers(cls, value: Union[JsonValue, List[OverrideTarget]]) -> List[OverrideTarget]:
        """Check that ``layers`` gives non-empty paths their lists of layers and sort it by path.

        Args:
            value (Union[JsonValue, List[OverrideTarget]]): The mapping of path to layers, or a list of
                ``OverrideTarget`` or of their mappings.

        Returns:
            List[OverrideTarget]: The targets sorted by path, each list in its order, ``[]`` for ``None``.

        Raises:
            SEOverrideReportInvalidLayers: If the value is no mapping or list, a path or a list is not valid or a
                path is given twice.
        """
        if value is None:
            return []
        message = "Must be a dict of non-empty strings to lists of override layers."
        targets: List[OverrideTarget] = []
        if isinstance(value, list):
            try:
                targets = [OverrideTarget.model_validate(item) for item in value]
            except (SEInvalidModelException, ValidationError) as error:
                raise SEOverrideReportInvalidLayers(f"Invalid layers: {value!r}.", message) from error
        elif isinstance(value, dict):
            for key, items in value.items():
                if not isinstance(key, str) or not key.strip() or not isinstance(items, list):
                    raise SEOverrideReportInvalidLayers(f"Invalid layers: {value!r}.", message)
                if not all(isinstance(item, (OverrideLayer, dict)) for item in items):
                    raise SEOverrideReportInvalidLayers(f"Invalid layers: {value!r}.", message)
                targets.append(OverrideTarget(path=key, layers=[OverrideLayer.model_validate(item) for item in items]))
        else:
            raise SEOverrideReportInvalidLayers(f"Invalid layers: {value!r}.", message)
        if len({target.path for target in targets}) != len(targets):
            raise SEOverrideReportInvalidLayers(f"Invalid layers: {value!r}.", "Must give each path once.")
        return sorted(targets, key=lambda target: target.path)

    @model_validator(mode="after")
    def validate_paths(self) -> OverrideReport:  # noqa: N804
        """Check the targets: applied ones are merged, skipped ones are not, and layered ones are applied.

        Returns:
            OverrideReport: The report itself.

        Raises:
            SEInvalidOverrideReportException: If an applied path is not merged, a skipped path is merged or a path
                with layers is not applied.
        """
        merged = {entry.key for entry in self.merged}
        for path in self.applied:
            if path not in merged:
                raise SEInvalidOverrideReportException(f"Invalid applied: {path!r}.", "Must be a key of merged.")
        for path in (entry.key for entry in self.skipped):
            if path in merged:
                raise SEInvalidOverrideReportException(f"Invalid skipped: {path!r}.", "Must not be a key of merged.")
        for path in (target.path for target in self.layers):
            if path not in self.applied:
                raise SEInvalidOverrideReportException(f"Invalid layers: {path!r}.", "Must be a target of applied.")
        return self

    @field_serializer("merged")
    def serialize_merged(self, merged: List[TextEntry]) -> Dict[str, str]:
        """Write ``merged`` back as the mapping of path to text.

        Args:
            merged (List[TextEntry]): The merged texts.

        Returns:
            Dict[str, str]: The text of each path, in the list's order.
        """
        return {entry.key: entry.value for entry in merged}

    @field_serializer("skipped")
    def serialize_skipped(self, skipped: List[TextEntry]) -> Dict[str, str]:
        """Write ``skipped`` back as the mapping of path to problem.

        Args:
            skipped (List[TextEntry]): The skipped paths.

        Returns:
            Dict[str, str]: The problem of each path, in the list's order.
        """
        return {entry.key: entry.value for entry in skipped}

    @field_serializer("layers")
    def serialize_layers(self, layers: List[OverrideTarget]) -> Dict[str, List[OverrideLayer]]:
        """Write ``layers`` back as the mapping of path to layers.

        Args:
            layers (List[OverrideTarget]): The layered targets.

        Returns:
            Dict[str, List[OverrideLayer]]: The layers of each path, in the list's order.
        """
        return {target.path: target.layers for target in layers}

    def layers_for(self, path: str) -> Optional[List[OverrideLayer]]:
        """Give the override files merged into one target.

        Args:
            path (str): The target path.

        Returns:
            Optional[List[OverrideLayer]]: Its layers, or ``None`` when no entry has that path.
        """
        return next((target.layers for target in self.layers if target.path == path), None)
