from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.registry.source.vendor.exception import (
    SEInvalidVendorCatalogException,
    SEVendorCatalogInvalidModels,
    SEVendorCatalogInvalidProviders,
    SEVendorCatalogInvalidTools,
)
from hscaffold.model.extension.registry.source.vendor.vendor import VendorCatalog

_EXCEPTIONS: Dict[str, Type[Exception]] = {
    "providers": SEVendorCatalogInvalidProviders,
    "tools": SEVendorCatalogInvalidTools,
    "models": SEVendorCatalogInvalidModels,
}


class TestVendorCatalog:
    def test_defaults(self) -> None:
        catalog = VendorCatalog()

        assert catalog.providers == []
        assert catalog.tools == []
        assert catalog.models == []

    def test_full_valid_construction(self) -> None:
        catalog = VendorCatalog(providers=["anthropic"], tools=["claude-code"], models=["opus"])

        assert catalog.providers == ["anthropic"]
        assert catalog.tools == ["claude-code"]
        assert catalog.models == ["opus"]

    @pytest.mark.parametrize("field", ["providers", "tools", "models"])
    def test_none_becomes_the_default(self, field: str) -> None:
        catalog = VendorCatalog.model_validate({field: None})

        assert getattr(catalog, field) == []

    @pytest.mark.parametrize("field", ["providers", "tools", "models"])
    @pytest.mark.parametrize("value", ["opus", 5, {"a": "b"}, ["ok", ""], ["ok", "   "], ["ok", 5], [None], [True]])
    def test_rejects_bad_values(self, field: str, value: JsonValue) -> None:
        with pytest.raises(_EXCEPTIONS[field]):
            VendorCatalog.model_validate({field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            VendorCatalog.model_validate({"colour": "red"})

    def test_round_trip(self) -> None:
        catalog = VendorCatalog(providers=["anthropic"], tools=["cursor"], models=["opus"])

        dumped = catalog.model_dump(mode="json")

        assert VendorCatalog.model_validate(dumped) == catalog

    @pytest.mark.parametrize("field", ["providers", "tools", "models"])
    def test_items_are_stripped_and_lower_cased(self, field: str) -> None:
        catalog = VendorCatalog.model_validate({field: ["  Anthropic ", "OPUS"]})

        assert getattr(catalog, field) == ["anthropic", "opus"]

    def test_the_exceptions_are_invalid_model_exceptions(self) -> None:
        for exception in _EXCEPTIONS.values():
            assert issubclass(exception, SEInvalidVendorCatalogException)
        assert issubclass(SEInvalidVendorCatalogException, SEInvalidModelException)

    def test_words_are_unique_and_sorted(self) -> None:
        catalog = VendorCatalog(
            providers=["openai", "Anthropic"], tools=["cursor", "openai"], models=["opus", "cursor"]
        )

        words: List[str] = catalog.words()

        assert words == ["anthropic", "cursor", "openai", "opus"]

    def test_words_of_an_empty_catalog_is_empty(self) -> None:
        assert VendorCatalog().words() == []
