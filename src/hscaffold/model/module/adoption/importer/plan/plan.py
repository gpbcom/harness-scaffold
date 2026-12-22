from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.adoption.importer.change.change import ImportedChange
from hscaffold.model.module.adoption.importer.enums import ImportSource
from hscaffold.model.module.adoption.importer.item.item import ImportItem
from hscaffold.model.module.adoption.importer.plan.exception import (
    SEImportPlanInvalidChanges,
    SEImportPlanInvalidCreate,
    SEImportPlanInvalidNotImported,
    SEImportPlanInvalidReplace,
    SEImportPlanInvalidSource,
    SEImportPlanInvalidUnchanged,
)


class ImportPlan(BaseModel):
    """What an import would do, decided and not yet written (UC-F2-08).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38), by Python name too.
        source (ImportSource): The kind of project read.
        create (List[ImportItem]): The new source IDs, with their kind and owner set.
        replace (List[ImportItem]): The source IDs already imported whose page differs.
        unchanged (List[ImportItem]): The source IDs already imported whose page is the same.
        not_imported (List[ImportItem]): The items left out, each with its reason.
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
    create: List[ImportItem] = Field(default=[], description="The new source IDs, with their kind and owner set.")
    replace: List[ImportItem] = Field(default=[], description="The source IDs already imported whose page differs.")
    unchanged: List[ImportItem] = Field(default=[], description="The source IDs already imported and the same.")
    not_imported: List[ImportItem] = Field(default=[], description="The items left out, each with its reason.")
    changes: List[ImportedChange] = Field(default=[], description="The OpenSpec changes read as deltas.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def writes(self) -> bool:
        """Tell whether the plan creates or replaces a page.

        Returns:
            bool: True when ``create`` or ``replace`` is not empty.
        """
        return bool(self.create or self.replace)

    @field_validator("source", mode="before")
    def validate_source(cls, value: JsonValue) -> ImportSource:
        """Check that ``source`` is an import source or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ImportSource: The source.

        Raises:
            SEImportPlanInvalidSource: If the value is no import source.
        """
        if isinstance(value, ImportSource):
            return value
        allowed = [source.value for source in ImportSource]
        if isinstance(value, str) and value.strip() in allowed:
            return ImportSource(value.strip())
        raise SEImportPlanInvalidSource(f"Invalid source: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("create", mode="before")
    def validate_create(cls, value: JsonValue) -> JsonValue:
        """Check that ``create`` is a list of import items, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, whose items the model then validates.

        Raises:
            SEImportPlanInvalidCreate: If the value is not a list of import items.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, (ImportItem, dict)) for item in value):
            raise SEImportPlanInvalidCreate("Invalid create.", "Must be a list of import items.")
        return list(value)

    @field_validator("replace", mode="before")
    def validate_replace(cls, value: JsonValue) -> JsonValue:
        """Check that ``replace`` is a list of import items, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, whose items the model then validates.

        Raises:
            SEImportPlanInvalidReplace: If the value is not a list of import items.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, (ImportItem, dict)) for item in value):
            raise SEImportPlanInvalidReplace("Invalid replace.", "Must be a list of import items.")
        return list(value)

    @field_validator("unchanged", mode="before")
    def validate_unchanged(cls, value: JsonValue) -> JsonValue:
        """Check that ``unchanged`` is a list of import items, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, whose items the model then validates.

        Raises:
            SEImportPlanInvalidUnchanged: If the value is not a list of import items.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, (ImportItem, dict)) for item in value):
            raise SEImportPlanInvalidUnchanged("Invalid unchanged.", "Must be a list of import items.")
        return list(value)

    @field_validator("not_imported", mode="before")
    def validate_not_imported(cls, value: JsonValue) -> JsonValue:
        """Check that ``not-imported`` is a list of import items, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, whose items the model then validates.

        Raises:
            SEImportPlanInvalidNotImported: If the value is not a list of import items.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, (ImportItem, dict)) for item in value):
            raise SEImportPlanInvalidNotImported("Invalid not-imported.", "Must be a list of import items.")
        return list(value)

    @field_validator("changes", mode="before")
    def validate_changes(cls, value: JsonValue) -> JsonValue:
        """Check that ``changes`` is a list of imported changes, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, whose items the model then validates.

        Raises:
            SEImportPlanInvalidChanges: If the value is not a list of imported changes.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, (ImportedChange, dict)) for item in value):
            raise SEImportPlanInvalidChanges("Invalid changes.", "Must be a list of imported changes.")
        return list(value)
