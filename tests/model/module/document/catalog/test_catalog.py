from __future__ import annotations

# Standard library imports
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.document.catalog.catalog import DocumentIconCatalog
from hscaffold.model.module.document.catalog.exception import (
    SEDocumentIconCatalogDuplicateIcon,
    SEDocumentIconCatalogDuplicateName,
    SEDocumentIconCatalogInvalidIcons,
    SEInvalidDocumentIconCatalogException,
)
from hscaffold.model.module.document.icon.icon import DocumentIcon

DONE: Dict[str, JsonValue] = {"name": "done", "group": "state", "icon": "✅", "words": ["done"]}
BLOCKED: Dict[str, JsonValue] = {"name": "blocked", "group": "state", "icon": "⛔", "words": ["blocked"]}
VALID: Dict[str, JsonValue] = {"icons": [DONE, BLOCKED]}


class TestDocumentIconCatalog:
    def test_defaults(self) -> None:
        with pytest.raises((SEInvalidDocumentIconCatalogException, ValidationError)):
            DocumentIconCatalog.model_validate({})

    def test_full_valid_construction(self) -> None:
        catalog = DocumentIconCatalog.model_validate(VALID)
        assert [icon.name for icon in catalog.icons] == ["done", "blocked"]
        assert all(isinstance(icon, DocumentIcon) for icon in catalog.icons)

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SEDocumentIconCatalogInvalidIcons):
            DocumentIconCatalog.model_validate({"icons": None})

    @pytest.mark.parametrize("value", [[], "done", 3, True])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEDocumentIconCatalogInvalidIcons) as raised:
            DocumentIconCatalog.model_validate({"icons": value})
        assert isinstance(raised.value, SEInvalidDocumentIconCatalogException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidDocumentIconCatalogException, ValidationError)):
            DocumentIconCatalog.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        catalog = DocumentIconCatalog.model_validate(VALID)
        assert DocumentIconCatalog.model_validate(catalog.model_dump()) == catalog
        assert DocumentIconCatalog.model_validate_json(catalog.model_dump_json()) == catalog

    def test_two_entries_sharing_an_icon_are_refused_naming_both_and_the_icon(self) -> None:
        twin: Dict[str, JsonValue] = {**BLOCKED, "icon": "✅"}
        with pytest.raises(SEDocumentIconCatalogDuplicateIcon) as raised:
            DocumentIconCatalog.model_validate({"icons": [DONE, twin]})
        message = str(raised.value)
        assert "done" in message
        assert "blocked" in message
        assert "✅" in message

    def test_two_entries_sharing_a_name_are_refused_naming_the_entry(self) -> None:
        twin: Dict[str, JsonValue] = {**BLOCKED, "name": "done"}
        with pytest.raises(SEDocumentIconCatalogDuplicateName) as raised:
            DocumentIconCatalog.model_validate({"icons": [DONE, twin]})
        assert "done" in str(raised.value)

    def test_the_duplicate_exceptions_belong_to_the_catalog_family(self) -> None:
        names: List[type] = [SEDocumentIconCatalogDuplicateIcon, SEDocumentIconCatalogDuplicateName]
        assert all(issubclass(kind, SEInvalidDocumentIconCatalogException) for kind in names)

    def test_the_model_is_frozen(self) -> None:
        catalog = DocumentIconCatalog.model_validate(VALID)
        with pytest.raises(ValidationError):
            catalog.icons = []
