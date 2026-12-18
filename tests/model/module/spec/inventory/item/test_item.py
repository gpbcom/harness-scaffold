from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.pack.enums import CodeItemKind
from hscaffold.model.module.spec.inventory.item.exception import (
    SEInvalidSpecInventoryItemException,
    SESpecInventoryItemInvalidCitations,
    SESpecInventoryItemInvalidFile,
    SESpecInventoryItemInvalidKind,
    SESpecInventoryItemInvalidLine,
    SESpecInventoryItemInvalidName,
    SESpecInventoryItemInvalidOwner,
    SESpecInventoryItemInvalidPack,
)
from hscaffold.model.module.spec.inventory.item.item import SpecInventoryItem

VALID: Dict[str, JsonValue] = {
    "kind": "class",
    "name": "Customer",
    "file": "src/app/customer.py",
    "line": 12,
    "pack": "python",
}


def an_item(**changes: JsonValue) -> SpecInventoryItem:
    data: Dict[str, JsonValue] = dict(VALID)
    data.update(changes)
    return SpecInventoryItem.model_validate(data)


class TestSpecInventoryItem:
    def test_defaults(self) -> None:
        item = an_item()
        assert item.citations == []
        assert item.owner == "unowned"
        assert SpecInventoryItem.UNOWNED == "unowned"
        assert SpecInventoryItem.LINE_MIN == 1

    @pytest.mark.parametrize("field", ["kind", "name", "file", "line", "pack"])
    def test_a_required_field_has_no_default(self, field: str) -> None:
        values = {key: value for key, value in VALID.items() if key != field}
        with pytest.raises(ValidationError):
            SpecInventoryItem.model_validate(values)

    def test_full_valid_construction(self) -> None:
        item = SpecInventoryItem(
            kind=CodeItemKind.ROUTE,
            name="GET /orders",
            file="api/orders.py",
            line=3,
            citations=["F4", "T3.08"],
            owner="F4",
            pack="python",
        )
        assert item.kind is CodeItemKind.ROUTE
        assert (item.name, item.file, item.line, item.pack) == ("GET /orders", "api/orders.py", 3, "python")
        assert item.citations == ["F4", "T3.08"]
        assert item.owner == "F4"

    @pytest.mark.parametrize(
        ("field", "default"),
        [("citations", []), ("owner", "unowned")],
    )
    def test_none_becomes_the_default(self, field: str, default: JsonValue) -> None:
        assert getattr(an_item(**{field: None}), field) == default

    @pytest.mark.parametrize("field", ["kind", "name", "file", "line", "pack"])
    def test_none_is_refused_for_a_required_field(self, field: str) -> None:
        with pytest.raises(SEInvalidSpecInventoryItemException):
            an_item(**{field: None})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("kind", "unknown", SESpecInventoryItemInvalidKind),
            ("kind", "", SESpecInventoryItemInvalidKind),
            ("kind", 3, SESpecInventoryItemInvalidKind),
            ("name", "", SESpecInventoryItemInvalidName),
            ("name", "   ", SESpecInventoryItemInvalidName),
            ("name", 3, SESpecInventoryItemInvalidName),
            ("file", "", SESpecInventoryItemInvalidFile),
            ("file", "   ", SESpecInventoryItemInvalidFile),
            ("file", 3, SESpecInventoryItemInvalidFile),
            ("file", "a\\b.py", SESpecInventoryItemInvalidFile),
            ("file", "/a/b.py", SESpecInventoryItemInvalidFile),
            ("file", "a/../b.py", SESpecInventoryItemInvalidFile),
            ("line", 0, SESpecInventoryItemInvalidLine),
            ("line", -1, SESpecInventoryItemInvalidLine),
            ("line", True, SESpecInventoryItemInvalidLine),
            ("line", "3", SESpecInventoryItemInvalidLine),
            ("citations", "F4", SESpecInventoryItemInvalidCitations),
            ("citations", [""], SESpecInventoryItemInvalidCitations),
            ("citations", [3], SESpecInventoryItemInvalidCitations),
            ("owner", "", SESpecInventoryItemInvalidOwner),
            ("owner", "customers", SESpecInventoryItemInvalidOwner),
            ("owner", "X4", SESpecInventoryItemInvalidOwner),
            ("owner", 3, SESpecInventoryItemInvalidOwner),
            ("pack", "", SESpecInventoryItemInvalidPack),
            ("pack", "   ", SESpecInventoryItemInvalidPack),
            ("pack", 3, SESpecInventoryItemInvalidPack),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            an_item(**{field: bad})

    @pytest.mark.parametrize("owner", ["F4", "F12", "T3", "T05", "unowned"])
    def test_an_owner_is_a_feature_a_ticket_or_unowned(self, owner: str) -> None:
        assert an_item(owner=owner).owner == owner

    def test_texts_are_stripped(self) -> None:
        item = an_item(name=" Customer ", pack=" python ")
        assert (item.name, item.pack) == ("Customer", "python")

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            an_item(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            an_item().line = 4

    def test_each_exception_derives_from_the_model_base(self) -> None:
        for exception in (
            SESpecInventoryItemInvalidCitations,
            SESpecInventoryItemInvalidFile,
            SESpecInventoryItemInvalidKind,
            SESpecInventoryItemInvalidLine,
            SESpecInventoryItemInvalidName,
            SESpecInventoryItemInvalidOwner,
            SESpecInventoryItemInvalidPack,
        ):
            assert issubclass(exception, SEInvalidSpecInventoryItemException)
        assert issubclass(SEInvalidSpecInventoryItemException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        item = an_item(citations=["F4"], owner="F4")
        assert SpecInventoryItem.model_validate(item.model_dump(by_alias=True)) == item
        assert SpecInventoryItem.model_validate_json(item.model_dump_json(by_alias=True)) == item
