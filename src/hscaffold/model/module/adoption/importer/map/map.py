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
from hscaffold.model.core.entry.text.exception import SEInvalidTextEntryException
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.extension.pack.relative.path.path import RelativePath
from hscaffold.model.module.adoption.importer.change.change import ImportedChange
from hscaffold.model.module.adoption.importer.enums import ImportSource
from hscaffold.model.module.adoption.importer.map.exception import (
    SEImportMapInvalidAliases,
    SEImportMapInvalidChanges,
    SEImportMapInvalidPages,
    SEImportMapInvalidSource,
    SEImportMapUnknownPage,
)


class ImportMap(BaseModel):
    """The content of ``.hscaffold/imports/<source>.json``: which page took each source ID.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38), by Python name too.
        source (ImportSource): The kind of project imported.
        aliases (List[TextEntry]): Each source ID, as ``key``, and its page ID, such as ``FR3`` and ``BR-F1-04``.
        pages (List[TextEntry]): Each page ID, as ``key``, and its path relative to the project root, with ``/``.
        changes (List[ImportedChange]): The OpenSpec changes imported.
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

    source: ImportSource = Field(description="The kind of project imported.")
    aliases: List[TextEntry] = Field(default=[], description="The source ID to the page ID.")
    pages: List[TextEntry] = Field(default=[], description="The page ID to its path relative to the project root.")
    changes: List[ImportedChange] = Field(default=[], description="The OpenSpec changes imported.")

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
            SEImportMapInvalidSource: If the value is no import source.
        """
        if isinstance(value, ImportSource):
            return value
        allowed = [source.value for source in ImportSource]
        if isinstance(value, str) and value.strip() in allowed:
            return ImportSource(value.strip())
        raise SEImportMapInvalidSource(f"Invalid source: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("aliases", mode="before")
    def validate_aliases(cls, value: Union[JsonValue, List[TextEntry]]) -> List[TextEntry]:
        """Read ``aliases`` from a mapping of source ID to page ID or from a list, and turn ``None`` into ``[]``.

        Args:
            value (Union[JsonValue, List[TextEntry]]): The raw input.

        Returns:
            List[TextEntry]: The stripped entries, in their order.

        Raises:
            SEImportMapInvalidAliases: If the value is no mapping or list of non-empty strings, or names a source ID
                twice.
        """
        if value is None:
            return []
        refusal = SEImportMapInvalidAliases("Invalid aliases.", "Must map non-empty strings to non-empty strings.")
        items: List[Union[JsonValue, TextEntry]] = []
        if isinstance(value, dict):
            items.extend({"key": key, "value": item} for key, item in value.items())
        elif isinstance(value, list):
            items.extend(value)
        else:
            raise refusal
        try:
            read = [TextEntry.model_validate(item) for item in items]
        except (SEInvalidTextEntryException, ValidationError) as error:
            raise refusal from error
        if not all(entry.key.strip() and entry.value.strip() for entry in read):
            raise refusal
        entries = [TextEntry(key=entry.key.strip(), value=entry.value.strip()) for entry in read]
        if len({entry.key for entry in entries}) != len(entries):
            raise refusal
        return entries

    @field_validator("pages", mode="before")
    def validate_pages(cls, value: Union[JsonValue, List[TextEntry]]) -> List[TextEntry]:
        """Read ``pages`` from a mapping of page ID to relative path or from a list, and turn ``None`` into ``[]``.

        Args:
            value (Union[JsonValue, List[TextEntry]]): The raw input.

        Returns:
            List[TextEntry]: The stripped entries, in their order.

        Raises:
            SEImportMapInvalidPages: If the value is no mapping or list of page IDs and relative POSIX paths, or names
                a page ID twice.
        """
        if value is None:
            return []
        refusal = SEImportMapInvalidPages(
            "Invalid pages.", "Must map page IDs to relative paths with / separators and no .. part."
        )
        items: List[Union[JsonValue, TextEntry]] = []
        if isinstance(value, dict):
            items.extend({"key": key, "value": item} for key, item in value.items())
        elif isinstance(value, list):
            items.extend(value)
        else:
            raise refusal
        try:
            read = [TextEntry.model_validate(item) for item in items]
        except (SEInvalidTextEntryException, ValidationError) as error:
            raise refusal from error
        if not all(entry.key.strip() and RelativePath().is_relative(entry.value, allow_root=False) for entry in read):
            raise refusal
        entries = [TextEntry(key=entry.key.strip(), value=entry.value.strip()) for entry in read]
        if len({entry.key for entry in entries}) != len(entries):
            raise refusal
        return entries

    @field_serializer("aliases")
    def serialize_aliases(self, aliases: List[TextEntry]) -> Dict[str, str]:
        """Write ``aliases`` back as the mapping of source ID to page ID.

        Args:
            aliases (List[TextEntry]): The aliases of the map.

        Returns:
            Dict[str, str]: The mapping, in the list's order.
        """
        return {entry.key: entry.value for entry in aliases}

    @field_serializer("pages")
    def serialize_pages(self, pages: List[TextEntry]) -> Dict[str, str]:
        """Write ``pages`` back as the mapping of page ID to path.

        Args:
            pages (List[TextEntry]): The pages of the map.

        Returns:
            Dict[str, str]: The mapping, in the list's order.
        """
        return {entry.key: entry.value for entry in pages}

    @field_validator("changes", mode="before")
    def validate_changes(cls, value: JsonValue) -> JsonValue:
        """Check that ``changes`` is a list of imported changes, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, whose items the model then validates.

        Raises:
            SEImportMapInvalidChanges: If the value is not a list of imported changes.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, (ImportedChange, dict)) for item in value):
            raise SEImportMapInvalidChanges("Invalid changes.", "Must be a list of imported changes.")
        return list(value)

    @model_validator(mode="after")
    def validate_aliases_known(self) -> ImportMap:  # noqa: N804
        """Check that every alias names a page of ``pages``.

        Returns:
            ImportMap: The map.

        Raises:
            SEImportMapUnknownPage: If an alias names a page ID that is not a key of ``pages``.
        """
        page_ids = {entry.key for entry in self.pages}
        for source_id, page_id in ((entry.key, entry.value) for entry in self.aliases):
            if page_id not in page_ids:
                raise SEImportMapUnknownPage(
                    f"Invalid aliases: {source_id!r} names {page_id!r}.", "Must name a page of pages."
                )
        return self

    def page_of(self, source_id: str) -> Optional[str]:
        """Give the page that took a source ID.

        Args:
            source_id (str): The ID the source gives the item.

        Returns:
            Optional[str]: The page ID, or ``None`` when the source ID was not imported.
        """
        return next((entry.value for entry in self.aliases if entry.key == source_id), None)
