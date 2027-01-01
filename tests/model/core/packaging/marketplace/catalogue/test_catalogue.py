from __future__ import annotations

# Standard library imports
import json
from typing import Dict, Type, Union

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.core.packaging.marketplace.catalogue.catalogue import MarketplaceCatalogue
from hscaffold.model.core.packaging.marketplace.catalogue.exception import (
    SEInvalidMarketplaceCatalogueException,
    SEMarketplaceCatalogueInvalidName,
    SEMarketplaceCatalogueInvalidOwner,
    SEMarketplaceCatalogueInvalidPlugins,
)
from hscaffold.model.core.packaging.marketplace.catalogue.owner.owner import MarketplaceOwner
from hscaffold.model.core.packaging.marketplace.entry.entry import CatalogueEntry


class TestMarketplaceCatalogue:
    DATA: Dict[str, JsonValue] = {
        "name": "hscaffold",
        "owner": {"name": "gpbcom"},
        "plugins": [
            {
                "name": "hscaffold",
                "source": "./hscaffold",
                "description": "Installs the engine.",
                "version": "1.2.3",
            }
        ],
    }
    EXCEPTIONS: Dict[str, Type[SEInvalidMarketplaceCatalogueException]] = {
        "name": SEMarketplaceCatalogueInvalidName,
        "owner": SEMarketplaceCatalogueInvalidOwner,
        "plugins": SEMarketplaceCatalogueInvalidPlugins,
    }

    def test_defaults(self) -> None:
        assert all(field.is_required() for field in MarketplaceCatalogue.model_fields.values())
        with pytest.raises(ValidationError):
            MarketplaceCatalogue.model_validate({})

    def test_full_valid_construction(self) -> None:
        catalogue = MarketplaceCatalogue.model_validate({**self.DATA, "name": "  hscaffold\n"})

        assert catalogue.name == "hscaffold"
        assert catalogue.owner == MarketplaceOwner(name="gpbcom")
        assert len(catalogue.plugins) == 1
        assert isinstance(catalogue.plugins[0], CatalogueEntry)
        assert catalogue.plugins[0].source == "./hscaffold"

    @pytest.mark.parametrize("field", ["name", "owner", "plugins"])
    def test_none_becomes_the_default(self, field: str) -> None:
        with pytest.raises(self.EXCEPTIONS[field]):
            MarketplaceCatalogue.model_validate({**self.DATA, field: None})

    @pytest.mark.parametrize("field", ["name", "owner", "plugins"])
    @pytest.mark.parametrize("value", ["", "   ", 1, True])
    def test_rejects_bad_values(self, field: str, value: JsonValue) -> None:
        with pytest.raises(self.EXCEPTIONS[field]):
            MarketplaceCatalogue.model_validate({**self.DATA, field: value})

    @pytest.mark.parametrize("value", ["Hscaffold", "h_scaffold", "h scaffold", "-h", "h-", ["hscaffold"]])
    def test_a_name_that_is_not_kebab_case_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEMarketplaceCatalogueInvalidName):
            MarketplaceCatalogue.model_validate({**self.DATA, "name": value})

    @pytest.mark.parametrize(
        "value",
        [
            {},
            {"email": "team@example.org"},
            {"name": "gpbcom", "email": "team@example.org"},
            {"name": ""},
            {"name": "   "},
            {"name": 1},
            {"name": True},
            {"name": None},
            ["gpbcom"],
            "gpbcom",
        ],
    )
    def test_an_owner_other_than_one_name_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEMarketplaceCatalogueInvalidOwner):
            MarketplaceCatalogue.model_validate({**self.DATA, "owner": value})

    @pytest.mark.parametrize("value", [MarketplaceOwner(name="gpbcom"), {"name": "  gpbcom\n"}])
    def test_an_owner_is_read_from_the_model_or_its_mapping(
        self, value: Union[MarketplaceOwner, Dict[str, str]]
    ) -> None:
        catalogue = MarketplaceCatalogue.model_validate({**self.DATA, "owner": value})

        assert catalogue.owner == MarketplaceOwner(name="gpbcom")

    def test_the_owner_of_today_is_read_and_dumped_back(self) -> None:
        catalogue = MarketplaceCatalogue.model_validate(self.DATA)

        assert catalogue.model_dump()["owner"] == {"name": "gpbcom"}
        assert json.dumps(catalogue.model_dump()) == json.dumps(self.DATA)
        assert json.dumps(catalogue.model_dump(mode="json", by_alias=True)) == json.dumps(self.DATA)
        assert catalogue.model_dump_json() == json.dumps(self.DATA, separators=(",", ":"))

    @pytest.mark.parametrize("value", [[], {}])
    def test_an_empty_plugins_list_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEMarketplaceCatalogueInvalidPlugins):
            MarketplaceCatalogue.model_validate({**self.DATA, "plugins": value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError, match="colour"):
            MarketplaceCatalogue.model_validate({**self.DATA, "colour": "red"})

    def test_round_trip(self) -> None:
        catalogue = MarketplaceCatalogue.model_validate(self.DATA)

        dumped = json.loads(json.dumps(catalogue.model_dump()))

        assert dumped == self.DATA
        assert MarketplaceCatalogue.model_validate(dumped) == catalogue

    def test_a_catalogue_cannot_be_changed(self) -> None:
        catalogue = MarketplaceCatalogue.model_validate(self.DATA)

        with pytest.raises(ValidationError):
            catalogue.name = "other"
