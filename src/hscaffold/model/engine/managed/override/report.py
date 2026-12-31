from __future__ import annotations

# Standard library imports
from typing import Dict, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.engine.managed.override.exception import (
    SEInvalidOverrideReportException,
    SEOverrideReportInvalidApplied,
    SEOverrideReportInvalidLayers,
    SEOverrideReportInvalidMerged,
    SEOverrideReportInvalidOrphans,
    SEOverrideReportInvalidSkipped,
)
from hscaffold.model.engine.managed.override.layer.layer import OverrideLayer


class OverrideReport(BaseModel):
    """The outcome of merging the overrides in one generation.

    Attributes:
        merged (Dict[str, str]): The text to write for each target path, plain or merged.
        applied (List[str]): The targets whose override was merged.
        skipped (Dict[str, str]): Each target path whose render was skipped, mapped to the problem.
        orphans (List[str]): The override paths that no generated target matches.
        layers (Dict[str, List[OverrideLayer]]): For each target, the override files merged into it in order, the
            company's first, then the project's.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    merged: Dict[str, str] = Field(default_factory=dict, description="The text to write for each target path.")
    applied: List[str] = Field(default_factory=list, description="The targets whose override was merged.")
    skipped: Dict[str, str] = Field(
        default_factory=dict, description="Each target path whose render was skipped, mapped to the problem."
    )
    orphans: List[str] = Field(default_factory=list, description="The override paths that no target matches.")
    layers: Dict[str, List[OverrideLayer]] = Field(
        default_factory=dict, description="For each target, the override files merged into it, in order."
    )

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("merged", mode="before")
    def validate_merged(cls, value: JsonValue) -> Dict[str, str]:
        """Check that ``merged`` maps non-empty strings to strings and sort it by key.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Dict[str, str]: The mapping sorted by key, ``{}`` for ``None``.

        Raises:
            SEOverrideReportInvalidMerged: If the value is no dict, a key or a value is not valid.
        """
        if value is None:
            return {}
        message = "Must be a dict of non-empty strings to strings."
        if not isinstance(value, dict):
            raise SEOverrideReportInvalidMerged(f"Invalid merged: {value!r}.", message)
        for key, item in value.items():
            if not isinstance(key, str) or not key or not isinstance(item, str):
                raise SEOverrideReportInvalidMerged(f"Invalid merged: {value!r}.", message)
        return {key: str(value[key]) for key in sorted(value)}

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
    def validate_skipped(cls, value: JsonValue) -> Dict[str, str]:
        """Check that ``skipped`` maps non-empty strings to non-empty strings and sort it by key.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Dict[str, str]: The mapping sorted by key, ``{}`` for ``None``.

        Raises:
            SEOverrideReportInvalidSkipped: If the value is no dict, a key or a value is not valid.
        """
        if value is None:
            return {}
        message = "Must be a dict of non-empty strings to non-empty strings."
        if not isinstance(value, dict):
            raise SEOverrideReportInvalidSkipped(f"Invalid skipped: {value!r}.", message)
        for key, item in value.items():
            if not isinstance(key, str) or not key or not isinstance(item, str) or not item:
                raise SEOverrideReportInvalidSkipped(f"Invalid skipped: {value!r}.", message)
        return {key: str(value[key]) for key in sorted(value)}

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
    def validate_layers(cls, value: JsonValue) -> Dict[str, List[OverrideLayer]]:
        """Check that ``layers`` maps non-empty strings to lists of layers and sort it by key.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Dict[str, List[OverrideLayer]]: The mapping sorted by key, each list in its order, ``{}`` for ``None``.

        Raises:
            SEOverrideReportInvalidLayers: If the value is no dict, a key or a list is not valid.
        """
        if value is None:
            return {}
        message = "Must be a dict of non-empty strings to lists of override layers."
        if not isinstance(value, dict):
            raise SEOverrideReportInvalidLayers(f"Invalid layers: {value!r}.", message)
        layers: Dict[str, List[OverrideLayer]] = {}
        for key, items in value.items():
            if not isinstance(key, str) or not key or not isinstance(items, list):
                raise SEOverrideReportInvalidLayers(f"Invalid layers: {value!r}.", message)
            if not all(isinstance(item, (OverrideLayer, dict)) for item in items):
                raise SEOverrideReportInvalidLayers(f"Invalid layers: {value!r}.", message)
            layers[key] = [OverrideLayer.model_validate(item) for item in items]
        return {key: layers[key] for key in sorted(layers)}

    @model_validator(mode="after")
    def validate_paths(self) -> OverrideReport:  # noqa: N804
        """Check the targets: applied ones are merged, skipped ones are not, and layered ones are applied.

        Returns:
            OverrideReport: The report itself.

        Raises:
            SEInvalidOverrideReportException: If an applied path is not merged, a skipped path is merged or a path
                with layers is not applied.
        """
        for path in self.applied:
            if path not in self.merged:
                raise SEInvalidOverrideReportException(f"Invalid applied: {path!r}.", "Must be a key of merged.")
        for path in self.skipped:
            if path in self.merged:
                raise SEInvalidOverrideReportException(f"Invalid skipped: {path!r}.", "Must not be a key of merged.")
        for path in self.layers:
            if path not in self.applied:
                raise SEInvalidOverrideReportException(f"Invalid layers: {path!r}.", "Must be a target of applied.")
        return self
