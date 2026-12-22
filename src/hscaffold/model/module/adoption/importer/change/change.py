from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.extension.pack.relative.path.path import RelativePath
from hscaffold.model.module.adoption.importer.change.exception import (
    SEImportedChangeInvalidAdded,
    SEImportedChangeInvalidFile,
    SEImportedChangeInvalidModified,
    SEImportedChangeInvalidName,
    SEImportedChangeInvalidRemoved,
    SEImportedChangeNoItem,
)


class ImportedChange(BaseModel):
    """One OpenSpec change read as a delta of requirements (E-F4-05).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38), by Python name too.
        name (str): The change folder's name, on one line.
        file (str): The change folder relative to the project root, with ``/``.
        added (List[str]): The source IDs ``<capability>/<requirement>`` of the ADDED requirements.
        modified (List[str]): The source IDs of the MODIFIED requirements.
        removed (List[str]): The source IDs of the REMOVED requirements.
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

    name: str = Field(description="The change folder's name, on one line.")
    file: str = Field(description="The change folder relative to the project root, with /.")
    added: List[str] = Field(default=[], description="The source IDs of the ADDED requirements.")
    modified: List[str] = Field(default=[], description="The source IDs of the MODIFIED requirements.")
    removed: List[str] = Field(default=[], description="The source IDs of the REMOVED requirements.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that ``name`` is a non-empty text on one line, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEImportedChangeInvalidName: If the value is no string, is empty or spans lines.
        """
        if not isinstance(value, str) or not value.strip() or len(value.strip().splitlines()) > 1:
            raise SEImportedChangeInvalidName(f"Invalid name: {value!r}.", "Must be a non-empty string on one line.")
        return value.strip()

    @field_validator("file", mode="before")
    def validate_file(cls, value: JsonValue) -> str:
        """Check that ``file`` is a relative POSIX path, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEImportedChangeInvalidFile: If the value is no string or no relative path.
        """
        if not isinstance(value, str) or not RelativePath().is_relative(value, allow_root=False):
            raise SEImportedChangeInvalidFile(
                f"Invalid file: {value!r}.", "Must be a relative path with / separators and no .. part."
            )
        return value.strip()

    @field_validator("added", mode="before")
    def validate_added(cls, value: JsonValue) -> JsonValue:
        """Check that ``added`` is a list of non-empty texts, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The stripped list.

        Raises:
            SEImportedChangeInvalidAdded: If the value is not a list of non-empty strings.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SEImportedChangeInvalidAdded("Invalid added.", "Must be a list of non-empty strings.")
        return [str(item).strip() for item in value]

    @field_validator("modified", mode="before")
    def validate_modified(cls, value: JsonValue) -> JsonValue:
        """Check that ``modified`` is a list of non-empty texts, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The stripped list.

        Raises:
            SEImportedChangeInvalidModified: If the value is not a list of non-empty strings.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SEImportedChangeInvalidModified("Invalid modified.", "Must be a list of non-empty strings.")
        return [str(item).strip() for item in value]

    @field_validator("removed", mode="before")
    def validate_removed(cls, value: JsonValue) -> JsonValue:
        """Check that ``removed`` is a list of non-empty texts, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The stripped list.

        Raises:
            SEImportedChangeInvalidRemoved: If the value is not a list of non-empty strings.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SEImportedChangeInvalidRemoved("Invalid removed.", "Must be a list of non-empty strings.")
        return [str(item).strip() for item in value]

    @model_validator(mode="after")
    def validate_has_item(self) -> ImportedChange:  # noqa: N804
        """Check that the change adds, modifies or removes at least one requirement.

        Returns:
            ImportedChange: The change.

        Raises:
            SEImportedChangeNoItem: If ``added``, ``modified`` and ``removed`` are all empty.
        """
        if not (self.added or self.modified or self.removed):
            raise SEImportedChangeNoItem("Invalid change: it holds no item.", "Add, modify or remove a requirement.")
        return self
