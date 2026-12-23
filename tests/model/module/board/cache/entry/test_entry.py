from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.cache.entry.entry import CacheEntry
from hscaffold.model.module.board.cache.entry.exception import (
    SECacheEntryInvalidClosed,
    SECacheEntryInvalidColumn,
    SECacheEntryInvalidRoadmapId,
    SEInvalidCacheEntryException,
)

VALID = {"roadmap-id": "T6.01"}


class TestCacheEntry:
    def test_defaults(self) -> None:
        entry = CacheEntry.model_validate(VALID)
        assert entry.roadmap_id == "T6.01"
        assert entry.column is None
        assert entry.closed is False

    def test_full_valid_construction(self) -> None:
        entry = CacheEntry(roadmap_id=" T6.01 ", column=TicketState.RUNNING, closed=True)
        assert entry.roadmap_id == "T6.01"
        assert entry.column is TicketState.RUNNING
        assert entry.closed is True

    @pytest.mark.parametrize("roadmap_id", ["P6", "E6.1", "T6.01"])
    def test_every_kind_of_roadmap_id_is_accepted(self, roadmap_id: str) -> None:
        assert CacheEntry.model_validate({"roadmap-id": roadmap_id}).roadmap_id == roadmap_id

    @pytest.mark.parametrize("state", list(TicketState))
    def test_a_column_value_becomes_a_ticket_state(self, state: TicketState) -> None:
        assert CacheEntry.model_validate({**VALID, "column": state.value}).column is state

    @pytest.mark.parametrize(("field", "default"), [("column", None), ("closed", False)])
    def test_none_becomes_the_default(self, field: str, default: JsonValue) -> None:
        entry = CacheEntry.model_validate({**VALID, field: None})
        assert getattr(entry, field) is default

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("roadmap-id", None, SECacheEntryInvalidRoadmapId),
            ("roadmap-id", "", SECacheEntryInvalidRoadmapId),
            ("roadmap-id", "X1", SECacheEntryInvalidRoadmapId),
            ("roadmap-id", "T6.1", SECacheEntryInvalidRoadmapId),
            ("roadmap-id", 3, SECacheEntryInvalidRoadmapId),
            ("column", "", SECacheEntryInvalidColumn),
            ("column", "nowhere", SECacheEntryInvalidColumn),
            ("column", 3, SECacheEntryInvalidColumn),
            ("column", True, SECacheEntryInvalidColumn),
            ("closed", "true", SECacheEntryInvalidClosed),
            ("closed", 0, SECacheEntryInvalidClosed),
            ("closed", 1, SECacheEntryInvalidClosed),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            CacheEntry.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidCacheEntryException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_a_missing_roadmap_id_is_refused(self) -> None:
        with pytest.raises((SEInvalidCacheEntryException, ValidationError)):
            CacheEntry.model_validate({})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidCacheEntryException, ValidationError)):
            CacheEntry.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        entry = CacheEntry.model_validate({**VALID, "column": "in-review", "closed": True})
        dumped = entry.model_dump(mode="json", by_alias=True)
        assert dumped == {"roadmap-id": "T6.01", "column": "in-review", "closed": True}
        assert CacheEntry.model_validate(dumped) == entry
        assert CacheEntry.model_validate_json(entry.model_dump_json(by_alias=True)) == entry

    def test_the_model_is_frozen(self) -> None:
        entry = CacheEntry.model_validate(VALID)
        with pytest.raises(ValidationError):
            entry.closed = True  # type: ignore[misc]
