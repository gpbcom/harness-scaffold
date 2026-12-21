from __future__ import annotations

# Standard library imports
import hashlib
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.persona.inventory.exception import (
    SEPersonaInventoryInvalidChecksum,
    SEPersonaInventoryInvalidPersonas,
)
from hscaffold.model.module.qa.persona.inventory.inventory import PersonaInventory


def a_checksum() -> str:
    return hashlib.sha256(b"x").hexdigest()


def an_inventory_data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {"checksum": a_checksum(), "personas": ["field-technician", "accountant"]}
    data.update(changes)
    return data


class TestPersonaInventory:
    def test_defaults(self) -> None:
        assert PersonaInventory.model_validate({"checksum": a_checksum()}).personas == []

    def test_full_valid_construction(self) -> None:
        inventory = PersonaInventory.model_validate(an_inventory_data())

        assert inventory.checksum == a_checksum()
        assert inventory.personas == ["accountant", "field-technician"]

    def test_personas_come_back_sorted(self) -> None:
        inventory = PersonaInventory.model_validate(an_inventory_data(personas=["zed", "alpha", "mid"]))

        assert inventory.personas == ["alpha", "mid", "zed"]

    def test_none_becomes_the_default(self) -> None:
        assert PersonaInventory.model_validate(an_inventory_data(personas=None)).personas == []

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("checksum", a_checksum().upper(), SEPersonaInventoryInvalidChecksum),
            ("checksum", "abc123", SEPersonaInventoryInvalidChecksum),
            ("checksum", None, SEPersonaInventoryInvalidChecksum),
            ("checksum", 3, SEPersonaInventoryInvalidChecksum),
            ("checksum", True, SEPersonaInventoryInvalidChecksum),
            ("checksum", "", SEPersonaInventoryInvalidChecksum),
            ("personas", "accountant", SEPersonaInventoryInvalidPersonas),
            ("personas", ["Not A Slug"], SEPersonaInventoryInvalidPersonas),
            ("personas", [True], SEPersonaInventoryInvalidPersonas),
            ("personas", ["accountant", "accountant"], SEPersonaInventoryInvalidPersonas),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            PersonaInventory.model_validate(an_inventory_data(**{field: bad}))

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            PersonaInventory.model_validate(an_inventory_data(unknown=1))

    def test_round_trip(self) -> None:
        inventory = PersonaInventory.model_validate(an_inventory_data())

        assert PersonaInventory.model_validate(inventory.model_dump(by_alias=True)) == inventory
