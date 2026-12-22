from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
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
        aliases (Dict[str, str]): The source ID to the page ID, such as ``FR3`` to ``BR-F1-04``.
        pages (Dict[str, str]): The page ID to its path relative to the project root, with ``/``.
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
    aliases: Dict[str, str] = Field(default={}, description="The source ID to the page ID.")
    pages: Dict[str, str] = Field(default={}, description="The page ID to its path relative to the project root.")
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
    def validate_aliases(cls, value: JsonValue) -> JsonValue:
        """Check that ``aliases`` maps non-empty source IDs to non-empty page IDs, and turn ``None`` into ``{}``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The stripped dictionary.

        Raises:
            SEImportMapInvalidAliases: If the value is not a dictionary of non-empty strings.
        """
        if value is None:
            return {}
        if not isinstance(value, dict) or not all(
            isinstance(key, str) and key.strip() and isinstance(page, str) and page.strip()
            for key, page in value.items()
        ):
            raise SEImportMapInvalidAliases("Invalid aliases.", "Must map non-empty strings to non-empty strings.")
        return {str(key).strip(): str(page).strip() for key, page in value.items()}

    @field_validator("pages", mode="before")
    def validate_pages(cls, value: JsonValue) -> JsonValue:
        """Check that ``pages`` maps page IDs to relative paths, and turn ``None`` into ``{}``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The stripped dictionary.

        Raises:
            SEImportMapInvalidPages: If the value is not a dictionary of page IDs and relative POSIX paths.
        """
        if value is None:
            return {}
        if not isinstance(value, dict) or not all(
            isinstance(key, str)
            and key.strip()
            and isinstance(path, str)
            and RelativePath().is_relative(path, allow_root=False)
            for key, path in value.items()
        ):
            raise SEImportMapInvalidPages(
                "Invalid pages.", "Must map page IDs to relative paths with / separators and no .. part."
            )
        return {str(key).strip(): str(path).strip() for key, path in value.items()}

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
        for source_id, page_id in self.aliases.items():
            if page_id not in self.pages:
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
        return self.aliases.get(source_id)
