from __future__ import annotations

# Standard library imports
import json
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.core.packaging.marketplace.entry.entry import CatalogueEntry
from hscaffold.model.core.packaging.marketplace.entry.exception import (
    SECatalogueEntryInvalidDescription,
    SECatalogueEntryInvalidName,
    SECatalogueEntryInvalidSource,
    SECatalogueEntryInvalidVersion,
    SEInvalidCatalogueEntryException,
)


class TestCatalogueEntry:
    DATA: Dict[str, str] = {
        "name": "hscaffold",
        "source": "./hscaffold",
        "description": "Installs the engine.",
        "version": "1.2.3",
    }
    EXCEPTIONS: Dict[str, Type[SEInvalidCatalogueEntryException]] = {
        "name": SECatalogueEntryInvalidName,
        "source": SECatalogueEntryInvalidSource,
        "description": SECatalogueEntryInvalidDescription,
        "version": SECatalogueEntryInvalidVersion,
    }

    def test_defaults(self) -> None:
        assert all(field.is_required() for field in CatalogueEntry.model_fields.values())
        with pytest.raises(ValidationError):
            CatalogueEntry.model_validate({})

    def test_full_valid_construction(self) -> None:
        entry = CatalogueEntry.model_validate({field: f"  {value}\n" for field, value in self.DATA.items()})

        assert entry.name == "hscaffold"
        assert entry.source == "./hscaffold"
        assert entry.description == "Installs the engine."
        assert entry.version == "1.2.3"

    @pytest.mark.parametrize("field", ["name", "source", "description", "version"])
    def test_none_becomes_the_default(self, field: str) -> None:
        with pytest.raises(self.EXCEPTIONS[field]):
            CatalogueEntry.model_validate({**self.DATA, field: None})

    @pytest.mark.parametrize("field", ["name", "source", "description", "version"])
    @pytest.mark.parametrize("value", ["", "   ", 1, True, ["hscaffold"]])
    def test_rejects_bad_values(self, field: str, value: JsonValue) -> None:
        with pytest.raises(self.EXCEPTIONS[field]):
            CatalogueEntry.model_validate({**self.DATA, field: value})

    @pytest.mark.parametrize("value", ["Hscaffold", "h_scaffold", "h scaffold", "-h", "h-", "h--s"])
    def test_a_name_that_is_not_kebab_case_is_refused(self, value: str) -> None:
        with pytest.raises(SECatalogueEntryInvalidName):
            CatalogueEntry.model_validate({**self.DATA, "name": value})

    @pytest.mark.parametrize("value", ["hscaffold", "/hscaffold", "../hscaffold", "https://example.org/x"])
    def test_a_source_not_starting_with_dot_slash_is_refused(self, value: str) -> None:
        with pytest.raises(SECatalogueEntryInvalidSource):
            CatalogueEntry.model_validate({**self.DATA, "source": value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError, match="colour"):
            CatalogueEntry.model_validate({**self.DATA, "colour": "red"})

    def test_round_trip(self) -> None:
        entry = CatalogueEntry.model_validate(self.DATA)

        dumped = json.loads(json.dumps(entry.model_dump()))

        assert dumped == self.DATA
        assert CatalogueEntry.model_validate(dumped) == entry

    def test_an_entry_cannot_be_changed(self) -> None:
        entry = CatalogueEntry.model_validate(self.DATA)

        with pytest.raises(ValidationError):
            entry.version = "9.9.9"
