from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.adoption.importer.change.change import ImportedChange
from hscaffold.model.module.adoption.importer.enums import ImportSource
from hscaffold.model.module.adoption.importer.item.item import ImportItem
from hscaffold.model.module.adoption.importer.reading.exception import (
    SEImportReadingInvalidChanges,
    SEImportReadingInvalidItems,
    SEImportReadingInvalidSource,
)


class ImportReading(BaseModel):
    """What a source reader found in a BMAD or OpenSpec project, nothing decided.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38), by Python name too.
        source (ImportSource): The kind of project read.
        items (List[ImportItem]): The items the source states.
        changes (List[ImportedChange]): The OpenSpec changes read as deltas.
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

    source: ImportSource = Field(description="The kind of project read.")
    items: List[ImportItem] = Field(default=[], description="The items the source states.")
    changes: List[ImportedChange] = Field(default=[], description="The OpenSpec changes read as deltas.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("source", mode="before")
    def validate_source(cls, value: JsonValue) -> ImportSource:
        """Check that ``source`` is an import source or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ImportSource: The source.

        Raises:
            SEImportReadingInvalidSource: If the value is no import source.
        """
        if isinstance(value, ImportSource):
            return value
        allowed = [source.value for source in ImportSource]
        if isinstance(value, str) and value.strip() in allowed:
            return ImportSource(value.strip())
        raise SEImportReadingInvalidSource(f"Invalid source: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("items", mode="before")
    def validate_items(cls, value: JsonValue) -> JsonValue:
        """Check that ``items`` is a list of import items, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, whose items the model then validates.

        Raises:
            SEImportReadingInvalidItems: If the value is not a list of import items.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, (ImportItem, dict)) for item in value):
            raise SEImportReadingInvalidItems("Invalid items.", "Must be a list of import items.")
        return list(value)

    @field_validator("changes", mode="before")
    def validate_changes(cls, value: JsonValue) -> JsonValue:
        """Check that ``changes`` is a list of imported changes, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, whose items the model then validates.

        Raises:
            SEImportReadingInvalidChanges: If the value is not a list of imported changes.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, (ImportedChange, dict)) for item in value):
            raise SEImportReadingInvalidChanges("Invalid changes.", "Must be a list of imported changes.")
        return list(value)
