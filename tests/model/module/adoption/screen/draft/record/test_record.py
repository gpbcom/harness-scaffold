from __future__ import annotations

# Standard library imports
from typing import Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.adoption.screen.draft.record.entry.entry import DraftEntry
from hscaffold.model.module.adoption.screen.draft.record.exception import (
    SEDraftRecordDuplicateEntry,
    SEDraftRecordInvalidEntries,
    SEDraftRecordInvalidVersion,
    SEInvalidDraftRecordException,
)
from hscaffold.model.module.adoption.screen.draft.record.record import DraftRecord


def an_entry(route: str = "/orders", interface: str = "shop", skeleton: bool = False) -> DraftEntry:
    return DraftEntry(
        interface=interface,
        route=route,
        page="docs/screens/s-f1-01-orders.md",
        digest="sha256:" + "0" * 64,
        skeleton=skeleton,
    )


class TestDraftRecord:
    def test_defaults(self) -> None:
        record = DraftRecord()
        assert record.version == DraftRecord.VERSION_MIN == 1
        assert record.entries == []

    def test_full_valid_construction(self) -> None:
        entry = an_entry()
        record = DraftRecord(version=2, entries=[entry])
        assert record.version == 2
        assert record.entries == [entry]

    def test_none_becomes_the_default(self) -> None:
        assert DraftRecord.model_validate({"version": None, "entries": None}) == DraftRecord()

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("version", 0, SEDraftRecordInvalidVersion),
            ("version", True, SEDraftRecordInvalidVersion),
            ("version", "1", SEDraftRecordInvalidVersion),
            ("entries", "entry", SEDraftRecordInvalidEntries),
            ("entries", [3], SEDraftRecordInvalidEntries),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            DraftRecord.model_validate({field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            DraftRecord.model_validate({"colour": "red"})

    def test_round_trip(self) -> None:
        record = DraftRecord(entries=[an_entry(), an_entry("/about", skeleton=True)])
        dumped = record.model_dump(mode="json", by_alias=True)
        assert set(dumped) == {"version", "entries"}
        assert set(dumped["entries"][0]) == {"interface", "route", "page", "digest", "skeleton"}
        assert DraftRecord.model_validate(dumped) == record
        assert DraftRecord.model_validate_json(record.model_dump_json(by_alias=True)) == record

    def test_two_entries_of_one_screen_are_refused(self) -> None:
        with pytest.raises(SEDraftRecordDuplicateEntry):
            DraftRecord(entries=[an_entry(), an_entry(skeleton=True)])

    def test_the_same_route_in_two_interfaces_is_not_a_duplicate(self) -> None:
        record = DraftRecord(entries=[an_entry(interface="shop"), an_entry(interface="admin")])
        assert len(record.entries) == 2

    def test_entry_finds_an_entry_by_interface_and_route(self) -> None:
        wanted = an_entry(interface="admin")
        record = DraftRecord(entries=[an_entry(), wanted])
        assert record.entry("admin", "/orders") == wanted

    @pytest.mark.parametrize(("interface", "route"), [("shop", "/absent"), ("desk", "/orders")])
    def test_entry_gives_none_when_no_entry_matches(self, interface: str, route: str) -> None:
        assert DraftRecord(entries=[an_entry()]).entry(interface, route) is None

    def test_with_entry_replaces_the_entry_of_the_same_screen(self) -> None:
        other = an_entry("/about")
        replacement = an_entry(skeleton=True)
        record = DraftRecord(version=2, entries=[other, an_entry()]).with_entry(replacement)
        assert record.version == 2
        assert record.entries == [other, replacement]

    def test_with_entry_adds_a_new_entry_and_sorts_by_interface_and_route(self) -> None:
        record = DraftRecord(entries=[an_entry("/b"), an_entry("/a")])
        added = an_entry("/z", interface="admin")
        assert record.with_entry(added).entries == [added, an_entry("/a"), an_entry("/b")]

    def test_with_entry_does_not_change_the_original(self) -> None:
        record = DraftRecord(entries=[an_entry()])
        record.with_entry(an_entry("/about"))
        record.with_entry(an_entry(skeleton=True))
        assert record.entries == [an_entry()]

    def test_the_model_is_frozen(self) -> None:
        record = DraftRecord()
        with pytest.raises(ValidationError):
            record.version = 2

    @pytest.mark.parametrize(
        "exception", [SEDraftRecordDuplicateEntry, SEDraftRecordInvalidEntries, SEDraftRecordInvalidVersion]
    )
    def test_every_exception_is_an_error_of_the_model(self, exception: Type[SEInvalidDraftRecordException]) -> None:
        assert issubclass(exception, SEInvalidDraftRecordException)
        assert issubclass(SEInvalidDraftRecordException, SEInvalidModelException)
