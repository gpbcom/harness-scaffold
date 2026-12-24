from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.adoption.screen.draft.record.entry.entry import DraftEntry
from hscaffold.model.module.adoption.screen.draft.record.exception import (
    SEDraftRecordDuplicateEntry,
    SEDraftRecordInvalidEntries,
    SEDraftRecordInvalidVersion,
)


class DraftRecord(BaseModel):
    """What the drawing remembers about every screen specification it wrote.

    Attributes:
        VERSION_MIN (int): The smallest version of the record.
        version (int): The version of the record.
        entries (List[DraftEntry]): The entries, one per interface and route.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    VERSION_MIN: ClassVar[int] = 1

    version: int = Field(default=1, description="The version of the record.")
    entries: List[DraftEntry] = Field(default=[], description="The entries, one per interface and route.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("version", mode="before")
    def validate_version(cls, value: JsonValue) -> int:
        """Check that ``version`` is at least ``VERSION_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The version, ``VERSION_MIN`` for ``None``.

        Raises:
            SEDraftRecordInvalidVersion: If the value is not an integer of at least the minimum.
        """
        if value is None:
            return cls.VERSION_MIN
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.VERSION_MIN:
            raise SEDraftRecordInvalidVersion(
                f"Invalid version: {value!r}.", f"Must be an integer of at least {cls.VERSION_MIN}."
            )
        return value

    @field_validator("entries", mode="before")
    def validate_entries(cls, value: JsonValue) -> JsonValue:
        """Keep a list of draft entries, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, whose items the model then validates.

        Raises:
            SEDraftRecordInvalidEntries: If the value is not a list of draft entries.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, (DraftEntry, dict)) for item in value):
            raise SEDraftRecordInvalidEntries("Invalid entries.", "Must be a list of draft entries.")
        return list(value)

    @model_validator(mode="after")
    def validate_unique_entries(self) -> DraftRecord:  # noqa: N804
        """Check that no two entries have the same interface and route.

        Returns:
            DraftRecord: The record.

        Raises:
            SEDraftRecordDuplicateEntry: If two entries share an interface and a route.
        """
        keys = set()
        for item in self.entries:
            key = (item.interface, item.route)
            if key in keys:
                raise SEDraftRecordDuplicateEntry(
                    f"Two entries have the interface {item.interface!r} and the route {item.route!r}.",
                    "Must list each screen once.",
                )
            keys.add(key)
        return self

    def entry(self, interface: str, route: str) -> Optional[DraftEntry]:
        """Find the entry of one screen.

        Args:
            interface (str): The name of the interface.
            route (str): The route of the screen.

        Returns:
            Optional[DraftEntry]: The entry, or ``None`` when there is none.
        """
        return next((item for item in self.entries if (item.interface, item.route) == (interface, route)), None)

    def with_entry(self, entry: DraftEntry) -> DraftRecord:
        """Return a copy in which the entry of a screen is replaced or added.

        Args:
            entry (DraftEntry): The new entry.

        Returns:
            DraftRecord: The copy, its entries sorted by interface and route, this record being left unchanged.
        """
        screen = (entry.interface, entry.route)
        others = [item for item in self.entries if (item.interface, item.route) != screen]
        entries = sorted([*others, entry], key=lambda item: (item.interface, item.route))
        return self.model_copy(update={"entries": entries})
