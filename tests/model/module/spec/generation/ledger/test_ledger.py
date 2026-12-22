from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.generation.ledger.entry.entry import GenerationEntry
from hscaffold.model.module.spec.generation.ledger.exception import (
    SEGenerationLedgerDuplicateEntry,
    SEGenerationLedgerInvalidEntries,
    SEGenerationLedgerInvalidRecord,
    SEInvalidGenerationLedgerException,
)
from hscaffold.model.module.spec.generation.ledger.ledger import GenerationLedger


def some_entries() -> List[JsonValue]:
    return [
        {"item-id": "TT-02.1", "spec-id": "D3", "path": "a/d3.md"},
        {"item-id": "TT-05", "spec-id": "Q1", "path": "a/q1.md"},
    ]


def a_ledger(**changes: JsonValue) -> GenerationLedger:
    data: Dict[str, JsonValue] = {"record": "docs/interview/record.md", "entries": some_entries()}
    data.update(changes)
    return GenerationLedger.model_validate(data)


class TestGenerationLedger:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            GenerationLedger.model_validate({})
        assert GenerationLedger.model_validate({"record": "r.md"}).entries == []

    def test_full_valid_construction(self) -> None:
        entry = GenerationEntry(item_id="TT-05", spec_id="Q1", path="a/q1.md")
        ledger = GenerationLedger(record="r.md", entries=[entry])
        assert ledger.record == "r.md"
        assert ledger.entries == [entry]

    def test_none_becomes_the_default(self) -> None:
        assert a_ledger(entries=None).entries == []

    def test_none_is_refused_for_the_record(self) -> None:
        with pytest.raises(SEGenerationLedgerInvalidRecord):
            a_ledger(record=None)

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("record", "", SEGenerationLedgerInvalidRecord),
            ("record", "   ", SEGenerationLedgerInvalidRecord),
            ("record", 3, SEGenerationLedgerInvalidRecord),
            ("record", True, SEGenerationLedgerInvalidRecord),
            ("entries", "TT-02", SEGenerationLedgerInvalidEntries),
            ("entries", {"item-id": "TT-02"}, SEGenerationLedgerInvalidEntries),
            ("entries", 3, SEGenerationLedgerInvalidEntries),
            ("entries", True, SEGenerationLedgerInvalidEntries),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_ledger(**{field: bad})

    def test_the_record_is_stripped(self) -> None:
        assert a_ledger(record=" r.md ").record == "r.md"

    def test_entries_are_accepted_as_instances(self) -> None:
        entry = GenerationEntry(item_id="TT-05", spec_id="Q1", path="a/q1.md")
        assert a_ledger(entries=[entry]).entries == [entry]  # type: ignore[list-item]

    def test_two_entries_for_one_item_are_refused(self) -> None:
        entries: List[JsonValue] = [
            {"item-id": "TT-02.1", "spec-id": "D3", "path": "a/d3.md"},
            {"item-id": "TT-02.1", "spec-id": "D4", "path": "a/d4.md"},
        ]
        with pytest.raises(SEGenerationLedgerDuplicateEntry):
            a_ledger(entries=entries)

    def test_two_entries_for_one_spec_id_are_refused(self) -> None:
        entries: List[JsonValue] = [
            {"item-id": "TT-02.1", "spec-id": "D3", "path": "a/d3.md"},
            {"item-id": "TT-02.2", "spec-id": "D3", "path": "a/d4.md"},
        ]
        with pytest.raises(SEGenerationLedgerDuplicateEntry):
            a_ledger(entries=entries)

    def test_the_entry_of_an_item_is_found(self) -> None:
        entry = a_ledger().entry("TT-05")
        assert entry is not None
        assert entry.spec_id == "Q1"

    @pytest.mark.parametrize("item_id", ["TT-99", "tt-05", "TT-0", ""])
    def test_an_item_without_an_entry_gives_none(self, item_id: str) -> None:
        assert a_ledger().entry(item_id) is None

    def test_an_empty_ledger_finds_nothing(self) -> None:
        assert a_ledger(entries=[]).entry("TT-05") is None

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_ledger(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_ledger().record = "other.md"

    @pytest.mark.parametrize(
        "exception",
        [SEGenerationLedgerDuplicateEntry, SEGenerationLedgerInvalidEntries, SEGenerationLedgerInvalidRecord],
    )
    def test_each_ledger_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidGenerationLedgerException)
        assert issubclass(SEInvalidGenerationLedgerException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        ledger = a_ledger()
        dumped = ledger.model_dump(by_alias=True)
        assert dumped["entries"][0]["item-id"] == "TT-02.1"
        assert GenerationLedger.model_validate(dumped) == ledger
        assert GenerationLedger.model_validate_json(ledger.model_dump_json(by_alias=True)) == ledger
