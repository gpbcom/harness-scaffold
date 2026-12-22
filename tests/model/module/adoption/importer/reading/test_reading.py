from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.adoption.importer.change.change import ImportedChange
from hscaffold.model.module.adoption.importer.enums import ImportSource
from hscaffold.model.module.adoption.importer.item.item import ImportItem
from hscaffold.model.module.adoption.importer.reading.exception import (
    SEImportReadingInvalidChanges,
    SEImportReadingInvalidItems,
    SEImportReadingInvalidSource,
    SEInvalidImportReadingException,
)
from hscaffold.model.module.adoption.importer.reading.reading import ImportReading


def an_item() -> ImportItem:
    return ImportItem(source_id="FR1", kind="br", title="T", text="x", file="a.md", line=1)


def a_change() -> ImportedChange:
    return ImportedChange(name="c", file="openspec/changes/c", added=["a/One"])


def a_reading(**changes: JsonValue) -> ImportReading:
    data: Dict[str, JsonValue] = {"source": "bmad"}
    data.update(changes)
    return ImportReading.model_validate(data)


class TestImportReading:
    def test_defaults(self) -> None:
        reading = a_reading()
        assert reading.source is ImportSource.BMAD
        assert reading.items == []
        assert reading.changes == []

    def test_a_missing_source_is_located_at_its_key(self) -> None:
        with pytest.raises(ValidationError) as caught:
            ImportReading.model_validate({})
        assert caught.value.errors()[0]["loc"] == ("source",)

    def test_full_valid_construction(self) -> None:
        item, change = an_item(), a_change()
        reading = ImportReading(source=ImportSource.OPENSPEC, items=[item], changes=[change])
        assert reading.source is ImportSource.OPENSPEC
        assert reading.items == [item]
        assert reading.changes == [change]

    @pytest.mark.parametrize("field", ["items", "changes"])
    def test_none_becomes_the_default(self, field: str) -> None:
        assert getattr(a_reading(**{field: None}), field) == []

    def test_a_source_is_accepted_as_its_value(self) -> None:
        assert a_reading(source="openspec").source is ImportSource.OPENSPEC

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("source", "unknown", SEImportReadingInvalidSource),
            ("source", 3, SEImportReadingInvalidSource),
            ("source", None, SEImportReadingInvalidSource),
            ("items", "item", SEImportReadingInvalidItems),
            ("items", [3], SEImportReadingInvalidItems),
            ("changes", "change", SEImportReadingInvalidChanges),
            ("changes", [3], SEImportReadingInvalidChanges),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_reading(**{field: bad})

    def test_items_and_changes_hold_dicts_as_models(self) -> None:
        item, change = an_item(), a_change()
        reading = a_reading(items=[item.model_dump(by_alias=True)], changes=[change.model_dump(by_alias=True)])
        assert reading.items == [item]
        assert reading.changes == [change]

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_reading().source = ImportSource.OPENSPEC

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_reading(colour="red")

    def test_the_exceptions_derive_from_the_model_base(self) -> None:
        exceptions: List[Type[SEInvalidImportReadingException]] = [
            SEImportReadingInvalidChanges,
            SEImportReadingInvalidItems,
            SEImportReadingInvalidSource,
        ]
        for exception in exceptions:
            assert issubclass(exception, SEInvalidImportReadingException)
        assert issubclass(SEInvalidImportReadingException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        reading = ImportReading(source=ImportSource.OPENSPEC, items=[an_item()], changes=[a_change()])
        assert ImportReading.model_validate(reading.model_dump(by_alias=True)) == reading
        assert ImportReading.model_validate_json(reading.model_dump_json(by_alias=True)) == reading
