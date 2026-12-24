from __future__ import annotations

from typing import Dict, List, Type, Union

import pytest
from pydantic import ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.adoption.screen.owner.exception import (
    SEInvalidOwnerScreensException,
    SEOwnerScreensInvalidItems,
    SEOwnerScreensInvalidOwner,
    SEOwnerScreensOwnerMismatch,
)
from hscaffold.model.module.adoption.screen.owner.owner import OwnerScreens
from hscaffold.model.module.spec.inventory.item.item import SpecInventoryItem

Item = Dict[str, Union[str, int]]
Value = Union[str, int, bool, List[Union[str, int, Item, None]], Item, None]


class TestOwnerScreens:
    @staticmethod
    def an_item(owner: str = "F4", name: str = "/a (Proposed)") -> Item:
        return {"kind": "screen", "name": name, "file": "src/a.py", "line": 1, "owner": owner, "pack": "python"}

    @pytest.fixture
    def values(self) -> Dict[str, Value]:
        return {"owner": "F4", "items": [self.an_item()]}

    def test_defaults(self) -> None:
        assert {name for name, field in OwnerScreens.model_fields.items() if field.is_required()} == {"owner", "items"}

    def test_full_valid_construction(self) -> None:
        first = SpecInventoryItem.model_validate(self.an_item(name="/b (Proposed)"))
        screens = OwnerScreens.model_validate({"owner": "  F4 ", "items": [first, self.an_item()]})
        assert screens.owner == "F4"
        assert screens.items == [first, SpecInventoryItem.model_validate(self.an_item())]

    @pytest.mark.parametrize(
        ("field", "exception"), [("owner", SEOwnerScreensInvalidOwner), ("items", SEOwnerScreensInvalidItems)]
    )
    def test_none_becomes_the_default(
        self, values: Dict[str, Value], field: str, exception: Type[SEInvalidOwnerScreensException]
    ) -> None:
        values[field] = None
        with pytest.raises(exception):
            OwnerScreens.model_validate(values)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("owner", "", SEOwnerScreensInvalidOwner),
            ("owner", "   ", SEOwnerScreensInvalidOwner),
            ("owner", "backoffice", SEOwnerScreensInvalidOwner),
            ("owner", 4, SEOwnerScreensInvalidOwner),
            ("owner", True, SEOwnerScreensInvalidOwner),
            ("owner", None, SEOwnerScreensInvalidOwner),
            ("items", [], SEOwnerScreensInvalidItems),
            ("items", "a screen", SEOwnerScreensInvalidItems),
            ("items", 7, SEOwnerScreensInvalidItems),
            ("items", {"kind": "screen"}, SEOwnerScreensInvalidItems),
            ("items", ["a screen"], SEOwnerScreensInvalidItems),
            ("items", [7], SEOwnerScreensInvalidItems),
            ("items", [None], SEOwnerScreensInvalidItems),
            ("items", None, SEOwnerScreensInvalidItems),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Dict[str, Value],
        field: str,
        value: Value,
        exception: Type[SEInvalidOwnerScreensException],
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            OwnerScreens.model_validate(values)

    def test_rejects_unknown_keys(self, values: Dict[str, Value]) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            OwnerScreens.model_validate(values)

    def test_round_trip(self, values: Dict[str, Value]) -> None:
        screens = OwnerScreens.model_validate(values)
        assert OwnerScreens.model_validate(screens.model_dump()) == screens
        assert OwnerScreens.model_validate_json(screens.model_dump_json()) == screens

    def test_the_unowned_owner_holds_the_unowned_items(self) -> None:
        item = self.an_item(owner=SpecInventoryItem.UNOWNED)
        screens = OwnerScreens.model_validate({"owner": SpecInventoryItem.UNOWNED, "items": [item]})
        assert screens.owner == SpecInventoryItem.UNOWNED
        assert screens.items == [SpecInventoryItem.model_validate(item)]

    @pytest.mark.parametrize("owner", ["F5", "T07", "unowned"])
    def test_an_item_of_another_owner_is_refused(self, owner: str) -> None:
        with pytest.raises(SEOwnerScreensOwnerMismatch):
            OwnerScreens.model_validate({"owner": "F4", "items": [self.an_item(), self.an_item(owner=owner)]})

    def test_the_model_is_frozen(self, values: Dict[str, Value]) -> None:
        screens = OwnerScreens.model_validate(values)
        with pytest.raises(ValidationError):
            screens.owner = "F5"

    def test_the_model_exception_subclasses_the_invalid_model_root(self) -> None:
        assert issubclass(SEInvalidOwnerScreensException, SEInvalidModelException)

    @pytest.mark.parametrize(
        "exception", [SEOwnerScreensInvalidItems, SEOwnerScreensInvalidOwner, SEOwnerScreensOwnerMismatch]
    )
    def test_every_exception_is_an_error_of_the_model(self, exception: Type[SEInvalidOwnerScreensException]) -> None:
        assert issubclass(exception, SEInvalidOwnerScreensException)
