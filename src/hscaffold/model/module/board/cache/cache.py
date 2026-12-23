from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.cache.entry.entry import CacheEntry
from hscaffold.model.module.board.cache.exception import (
    SEBoardCacheDuplicateEntry,
    SEBoardCacheDuplicatePending,
    SEBoardCacheInvalidEntries,
    SEBoardCacheInvalidPending,
)
from hscaffold.model.module.board.cache.pending.pending import PendingMove


class BoardCache(BaseModel):
    """The local, untracked cache of the board: each item's column and the pending moves (E-F6-01, BR-F6-02).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates defaults and reads kebab-case
            aliases and field names.
        entries (List[CacheEntry]): What is known about each item, one entry per roadmap id.
        pending (List[PendingMove]): The moves the board tool has not received yet, one per roadmap id.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
    )

    entries: List[CacheEntry] = Field(default=[], description="What is known about each item.")
    pending: List[PendingMove] = Field(default=[], description="The moves the board tool has not received yet.")

    @field_validator("entries", mode="before")
    def validate_entries(cls, value: JsonValue) -> JsonValue:
        """Check that ``entries`` is a list of cache entries or their mappings, and give ``None`` the empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The cache entries, for Pydantic to build.

        Raises:
            SEBoardCacheInvalidEntries: If the value is no list, or holds an item that is no mapping or model.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, (dict, CacheEntry)) for item in value):
            raise SEBoardCacheInvalidEntries(f"Invalid entries: {value!r}.", "Must be a list of cache entries.")
        return list(value)

    @field_validator("pending", mode="before")
    def validate_pending(cls, value: JsonValue) -> JsonValue:
        """Check that ``pending`` is a list of pending moves or their mappings, and give ``None`` the empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The pending moves, for Pydantic to build.

        Raises:
            SEBoardCacheInvalidPending: If the value is no list, or holds an item that is no mapping or model.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, (dict, PendingMove)) for item in value):
            raise SEBoardCacheInvalidPending(f"Invalid pending: {value!r}.", "Must be a list of pending moves.")
        return list(value)

    @model_validator(mode="after")
    def validate_distinct(self) -> BoardCache:  # noqa: N804
        """Check that the entries, and the pending moves, have distinct roadmap ids.

        Returns:
            BoardCache: The model.

        Raises:
            SEBoardCacheDuplicateEntry: If two entries share a roadmap id.
            SEBoardCacheDuplicatePending: If two pending moves share a roadmap id.
        """
        if len({entry.roadmap_id for entry in self.entries}) != len(self.entries):
            raise SEBoardCacheDuplicateEntry(
                f"Invalid entries: {[entry.roadmap_id for entry in self.entries]!r}.",
                "Every roadmap id must appear once.",
            )
        if len({move.roadmap_id for move in self.pending}) != len(self.pending):
            raise SEBoardCacheDuplicatePending(
                f"Invalid pending: {[move.roadmap_id for move in self.pending]!r}.",
                "Every roadmap id must appear once.",
            )
        return self

    ############################
    # Internal Helpers Methods #
    ############################

    def _with_entry(self, entry: CacheEntry) -> List[CacheEntry]:
        """Build the entries with one added or replaced, sorted by roadmap id.

        Args:
            entry (CacheEntry): The entry to put.

        Returns:
            List[CacheEntry]: The new entries.
        """
        others = [item for item in self.entries if item.roadmap_id != entry.roadmap_id]
        return sorted([*others, entry], key=lambda item: item.roadmap_id)

    def _without_move(self, roadmap_id: str) -> List[PendingMove]:
        """Build the pending moves without that of one item.

        Args:
            roadmap_id (str): The roadmap id of the item.

        Returns:
            List[PendingMove]: The other pending moves, in their order.
        """
        return [move for move in self.pending if move.roadmap_id != roadmap_id]

    ############################
    # Publicly Exposed Methods #
    ############################

    def find(self, roadmap_id: str) -> Optional[CacheEntry]:
        """Find the entry of an item.

        Args:
            roadmap_id (str): The roadmap id to look for.

        Returns:
            Optional[CacheEntry]: The entry, or ``None``.
        """
        return next((entry for entry in self.entries if entry.roadmap_id == roadmap_id), None)

    def state_of(self, roadmap_id: str) -> Optional[TicketState]:
        """Give the column of an item.

        Args:
            roadmap_id (str): The roadmap id of the item.

        Returns:
            Optional[TicketState]: The column, or ``None`` when it is not known.
        """
        entry = self.find(roadmap_id)
        return entry.column if entry else None

    def is_closed(self, roadmap_id: str) -> bool:
        """Tell whether an item is closed.

        Args:
            roadmap_id (str): The roadmap id of the item.

        Returns:
            bool: Whether it is closed, ``False`` when it has no entry.
        """
        entry = self.find(roadmap_id)
        return entry.closed if entry else False

    def moved(self, roadmap_id: str, state: TicketState) -> BoardCache:
        """Build a cache where an item is in a column and has no pending move.

        Args:
            roadmap_id (str): The roadmap id of the item.
            state (TicketState): The column it moved to.

        Returns:
            BoardCache: The new validated cache.
        """
        entry = CacheEntry(roadmap_id=roadmap_id, column=state, closed=self.is_closed(roadmap_id))
        return BoardCache(entries=self._with_entry(entry), pending=self._without_move(entry.roadmap_id))

    def closed_item(self, roadmap_id: str) -> BoardCache:
        """Build a cache where an item is closed.

        Args:
            roadmap_id (str): The roadmap id of the item.

        Returns:
            BoardCache: The new validated cache.
        """
        entry = CacheEntry(roadmap_id=roadmap_id, column=self.state_of(roadmap_id), closed=True)
        return BoardCache(entries=self._with_entry(entry), pending=self.pending)

    def queued(self, roadmap_id: str, state: TicketState) -> BoardCache:
        """Build a cache where the move of an item is pending, in place of any earlier one.

        Args:
            roadmap_id (str): The roadmap id of the item.
            state (TicketState): The column it is to move to.

        Returns:
            BoardCache: The new validated cache.
        """
        move = PendingMove(roadmap_id=roadmap_id, state=state)
        return BoardCache(entries=self.entries, pending=[*self._without_move(move.roadmap_id), move])
