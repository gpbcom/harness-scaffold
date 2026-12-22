from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.adoption.importer.change.change import ImportedChange
from hscaffold.model.module.adoption.importer.change.exception import (
    SEImportedChangeInvalidAdded,
    SEImportedChangeInvalidFile,
    SEImportedChangeInvalidModified,
    SEImportedChangeInvalidName,
    SEImportedChangeInvalidRemoved,
    SEImportedChangeNoItem,
    SEInvalidImportedChangeException,
)


def a_data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {
        "name": "add-2fa",
        "file": "openspec/changes/add-2fa",
        "added": ["auth/Two factor"],
    }
    data.update(changes)
    return data


def a_change(**changes: JsonValue) -> ImportedChange:
    return ImportedChange.model_validate(a_data(**changes))


class TestImportedChange:
    def test_defaults(self) -> None:
        change = a_change()
        assert change.name == "add-2fa"
        assert change.file == "openspec/changes/add-2fa"
        assert change.added == ["auth/Two factor"]
        assert change.modified == []
        assert change.removed == []

    @pytest.mark.parametrize("field", ["name", "file"])
    def test_a_missing_required_key_is_located_at_its_key(self, field: str) -> None:
        data = a_data()
        del data[field]
        with pytest.raises(ValidationError) as caught:
            ImportedChange.model_validate(data)
        assert caught.value.errors()[0]["loc"] == (field,)

    def test_full_valid_construction(self) -> None:
        change = ImportedChange(
            name="rework",
            file="openspec/changes/rework",
            added=["a/One"],
            modified=["a/Two"],
            removed=["a/Three"],
        )
        assert change.added == ["a/One"]
        assert change.modified == ["a/Two"]
        assert change.removed == ["a/Three"]

    @pytest.mark.parametrize("field", ["added", "modified", "removed"])
    def test_none_becomes_the_default(self, field: str) -> None:
        items: Dict[str, JsonValue] = {"added": ["a/One"], "modified": ["a/Two"], "removed": ["a/Three"]}
        items[field] = None
        change = a_change(**items)
        assert getattr(change, field) == []

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("name", "", SEImportedChangeInvalidName),
            ("name", "   ", SEImportedChangeInvalidName),
            ("name", "two\nlines", SEImportedChangeInvalidName),
            ("name", 3, SEImportedChangeInvalidName),
            ("file", "", SEImportedChangeInvalidFile),
            ("file", "/abs/changes/x", SEImportedChangeInvalidFile),
            ("file", "openspec\\changes", SEImportedChangeInvalidFile),
            ("file", "../x", SEImportedChangeInvalidFile),
            ("file", 3, SEImportedChangeInvalidFile),
            ("added", "a/One", SEImportedChangeInvalidAdded),
            ("added", [3], SEImportedChangeInvalidAdded),
            ("added", [""], SEImportedChangeInvalidAdded),
            ("modified", "a/One", SEImportedChangeInvalidModified),
            ("modified", [3], SEImportedChangeInvalidModified),
            ("modified", [""], SEImportedChangeInvalidModified),
            ("removed", "a/One", SEImportedChangeInvalidRemoved),
            ("removed", [3], SEImportedChangeInvalidRemoved),
            ("removed", [""], SEImportedChangeInvalidRemoved),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_change(**{field: bad})

    def test_a_change_with_no_item_is_refused(self) -> None:
        with pytest.raises(SEImportedChangeNoItem):
            a_change(added=[], modified=[], removed=[])

    def test_a_change_with_every_list_none_is_refused(self) -> None:
        with pytest.raises(SEImportedChangeNoItem):
            a_change(added=None, modified=None, removed=None)

    @pytest.mark.parametrize("field", ["added", "modified", "removed"])
    def test_one_kind_of_item_is_enough(self, field: str) -> None:
        items: Dict[str, JsonValue] = {"added": [], "modified": [], "removed": []}
        items[field] = ["a/One"]
        change = a_change(**items)
        assert getattr(change, field) == ["a/One"]

    def test_the_strings_are_stripped(self) -> None:
        change = a_change(name=" add-2fa ", added=[" a/One "])
        assert change.name == "add-2fa"
        assert change.added == ["a/One"]

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_change().name = "other"

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_change(colour="red")

    def test_the_exceptions_derive_from_the_model_base(self) -> None:
        for exception in (
            SEImportedChangeInvalidAdded,
            SEImportedChangeInvalidFile,
            SEImportedChangeInvalidModified,
            SEImportedChangeInvalidName,
            SEImportedChangeInvalidRemoved,
            SEImportedChangeNoItem,
        ):
            assert issubclass(exception, SEInvalidImportedChangeException)
        assert issubclass(SEInvalidImportedChangeException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        change = a_change(modified=["a/Two"])
        assert ImportedChange.model_validate(change.model_dump(by_alias=True)) == change
        assert ImportedChange.model_validate_json(change.model_dump_json(by_alias=True)) == change
