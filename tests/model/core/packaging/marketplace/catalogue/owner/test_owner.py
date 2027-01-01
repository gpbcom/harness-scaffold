from __future__ import annotations

# Standard library imports
import json
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.packaging.marketplace.catalogue.owner.exception import (
    SEInvalidMarketplaceOwnerException,
    SEMarketplaceOwnerInvalidName,
)
from hscaffold.model.core.packaging.marketplace.catalogue.owner.owner import MarketplaceOwner


class TestMarketplaceOwner:
    DATA: Dict[str, JsonValue] = {"name": "gpbcom"}

    def test_defaults(self) -> None:
        assert all(field.is_required() for field in MarketplaceOwner.model_fields.values())
        with pytest.raises(ValidationError):
            MarketplaceOwner.model_validate({})

    def test_full_valid_construction(self) -> None:
        assert MarketplaceOwner.model_validate({"name": "  gpbcom\n"}).name == "gpbcom"

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SEMarketplaceOwnerInvalidName):
            MarketplaceOwner.model_validate({"name": None})

    @pytest.mark.parametrize("value", ["", "   ", 1, True, ["gpbcom"]])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEMarketplaceOwnerInvalidName) as raised:
            MarketplaceOwner.model_validate({"name": value})

        assert isinstance(raised.value, SEInvalidMarketplaceOwnerException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError, match="colour"):
            MarketplaceOwner.model_validate({**self.DATA, "colour": "red"})

    def test_round_trip(self) -> None:
        owner = MarketplaceOwner.model_validate(self.DATA)

        dumped = json.loads(json.dumps(owner.model_dump()))

        assert dumped == self.DATA
        assert MarketplaceOwner.model_validate(dumped) == owner

    def test_an_owner_cannot_be_changed(self) -> None:
        owner = MarketplaceOwner.model_validate(self.DATA)

        with pytest.raises(ValidationError):
            owner.name = "other"
