from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.cache.cache import BoardCache
from hscaffold.model.module.board.cache.entry.entry import CacheEntry
from hscaffold.model.module.board.cache.entry.exception import SECacheEntryInvalidColumn
from hscaffold.model.module.board.cache.exception import (
    SEBoardCacheDuplicateEntry,
    SEBoardCacheDuplicatePending,
    SEBoardCacheInvalidEntries,
    SEBoardCacheInvalidPending,
    SEInvalidBoardCacheException,
)
from hscaffold.model.module.board.cache.pending.pending import PendingMove

ENTRY = {"roadmap-id": "T6.02", "column": "ready", "closed": True}
EPIC = {"roadmap-id": "E6.1", "column": "backlog", "closed": False}
MOVE = {"roadmap-id": "T6.02", "state": "running"}
OTHER_MOVE = {"roadmap-id": "T6.03", "state": "planned"}


class TestBoardCache:
    def test_defaults(self) -> None:
        cache = BoardCache()
        assert cache.entries == []
        assert cache.pending == []

    def test_full_valid_construction(self) -> None:
        cache = BoardCache.model_validate({"entries": [ENTRY, EPIC], "pending": [MOVE, OTHER_MOVE]})
        assert [entry.roadmap_id for entry in cache.entries] == ["T6.02", "E6.1"]
        assert [move.roadmap_id for move in cache.pending] == ["T6.02", "T6.03"]
        assert all(isinstance(entry, CacheEntry) for entry in cache.entries)
        assert all(isinstance(move, PendingMove) for move in cache.pending)

    @pytest.mark.parametrize("field", ["entries", "pending"])
    def test_none_becomes_the_default(self, field: str) -> None:
        assert getattr(BoardCache.model_validate({field: None}), field) == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("entries", "T6.02", SEBoardCacheInvalidEntries),
            ("entries", 3, SEBoardCacheInvalidEntries),
            ("entries", True, SEBoardCacheInvalidEntries),
            ("pending", "T6.02", SEBoardCacheInvalidPending),
            ("pending", 3, SEBoardCacheInvalidPending),
            ("pending", True, SEBoardCacheInvalidPending),
            ("entries", [{**ENTRY, "column": "nowhere"}], SECacheEntryInvalidColumn),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            BoardCache.model_validate({field: value})
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidBoardCacheException, ValidationError)):
            BoardCache.model_validate({"colour": "red"})

    def test_round_trip(self) -> None:
        cache = BoardCache.model_validate({"entries": [ENTRY, EPIC], "pending": [MOVE]})
        dumped = cache.model_dump(mode="json", by_alias=True)
        assert dumped == {"entries": [ENTRY, EPIC], "pending": [MOVE]}
        assert BoardCache.model_validate(dumped) == cache
        assert BoardCache.model_validate_json(cache.model_dump_json(by_alias=True)) == cache

    def test_duplicate_entries_are_refused(self) -> None:
        with pytest.raises(SEBoardCacheDuplicateEntry):
            BoardCache.model_validate({"entries": [ENTRY, {"roadmap-id": "T6.02"}]})

    def test_duplicate_pending_moves_are_refused(self) -> None:
        with pytest.raises(SEBoardCacheDuplicatePending):
            BoardCache.model_validate({"pending": [MOVE, {**MOVE, "state": "done"}]})

    def test_find_returns_the_entry_or_none(self) -> None:
        cache = BoardCache.model_validate({"entries": [ENTRY, EPIC]})
        assert cache.find("T6.02") == CacheEntry.model_validate(ENTRY)
        assert cache.find("T9.99") is None

    def test_state_of_returns_the_column_or_none(self) -> None:
        cache = BoardCache.model_validate({"entries": [ENTRY, {"roadmap-id": "T6.04"}]})
        assert cache.state_of("T6.02") is TicketState.READY
        assert cache.state_of("T6.04") is None
        assert cache.state_of("T9.99") is None

    def test_is_closed_is_false_for_a_missing_entry(self) -> None:
        cache = BoardCache.model_validate({"entries": [ENTRY, EPIC]})
        assert cache.is_closed("T6.02") is True
        assert cache.is_closed("E6.1") is False
        assert cache.is_closed("T9.99") is False

    def test_moved_sets_the_column_and_keeps_closed(self) -> None:
        cache = BoardCache.model_validate({"entries": [ENTRY]})
        moved = cache.moved("T6.02", TicketState.DONE)
        assert moved.state_of("T6.02") is TicketState.DONE
        assert moved.is_closed("T6.02") is True

    def test_moved_adds_a_missing_entry_and_sorts_the_entries(self) -> None:
        cache = BoardCache.model_validate({"entries": [ENTRY, EPIC]})
        moved = cache.moved("T6.01", TicketState.PLANNED)
        assert [entry.roadmap_id for entry in moved.entries] == ["E6.1", "T6.01", "T6.02"]
        assert moved.state_of("T6.01") is TicketState.PLANNED
        assert moved.is_closed("T6.01") is False

    def test_moved_removes_only_the_pending_move_of_that_id(self) -> None:
        cache = BoardCache.model_validate({"pending": [MOVE, OTHER_MOVE]})
        moved = cache.moved("T6.02", TicketState.RUNNING)
        assert moved.pending == [PendingMove.model_validate(OTHER_MOVE)]

    def test_closed_item_closes_the_entry_and_keeps_its_column(self) -> None:
        cache = BoardCache.model_validate({"entries": [EPIC]})
        closed = cache.closed_item("E6.1")
        assert closed.is_closed("E6.1") is True
        assert closed.state_of("E6.1") is TicketState.BACKLOG

    def test_closed_item_adds_a_missing_entry_and_sorts_the_entries(self) -> None:
        cache = BoardCache.model_validate({"entries": [ENTRY, EPIC]})
        closed = cache.closed_item("T6.01")
        assert [entry.roadmap_id for entry in closed.entries] == ["E6.1", "T6.01", "T6.02"]
        assert closed.is_closed("T6.01") is True
        assert closed.state_of("T6.01") is None

    def test_queued_replaces_an_earlier_move_and_puts_it_last(self) -> None:
        cache = BoardCache.model_validate({"entries": [ENTRY], "pending": [MOVE, OTHER_MOVE]})
        queued = cache.queued("T6.02", TicketState.DONE)
        assert queued.pending == [
            PendingMove.model_validate(OTHER_MOVE),
            PendingMove(roadmap_id="T6.02", state=TicketState.DONE),
        ]
        assert queued.entries == cache.entries

    def test_queued_adds_a_first_move(self) -> None:
        queued = BoardCache().queued("T6.02", TicketState.RUNNING)
        assert queued.pending == [PendingMove.model_validate(MOVE)]
        assert queued.entries == []

    @pytest.mark.parametrize("method", ["moved", "closed_item", "queued"])
    def test_every_change_returns_a_new_cache_and_leaves_the_old_one_unchanged(self, method: str) -> None:
        values = {"entries": [ENTRY, EPIC], "pending": [MOVE]}
        cache = BoardCache.model_validate(values)
        match method:
            case "moved":
                changed = cache.moved("T6.02", TicketState.DONE)
            case "closed_item":
                changed = cache.closed_item("E6.1")
            case _:
                changed = cache.queued("T6.02", TicketState.DONE)
        assert changed is not cache
        assert changed != cache
        assert cache == BoardCache.model_validate(values)

    def test_the_model_is_frozen(self) -> None:
        cache = BoardCache()
        with pytest.raises(ValidationError):
            cache.entries = []  # type: ignore[misc]
