from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.notion.database.database import NotionDatabase
from hscaffold.model.extension.adapter.pm.notion.database.exception import (
    SEInvalidNotionDatabaseException,
    SENotionDatabaseInvalidId,
    SENotionDatabaseInvalidName,
    SENotionDatabaseInvalidProperties,
    SENotionDatabaseInvalidUrl,
)

FULL = {
    "id": "d1",
    "name": "Board",
    "url": "https://example.com/d1",
    "properties": {"Status": {"type": "status", "status": {"options": [{"name": "Done"}]}}},
}


class TestNotionDatabase:
    def test_defaults(self) -> None:
        database = NotionDatabase.model_validate({})
        assert database.id is None
        assert database.name is None
        assert database.url is None
        assert database.properties == {}

    def test_full_valid_construction(self) -> None:
        database = NotionDatabase.model_validate(
            {**FULL, "id": " d1 ", "name": " Board ", "url": " https://example.com/d1 "}
        )
        assert database.id == "d1"
        assert database.name == "Board"
        assert database.url == "https://example.com/d1"
        assert database.properties == FULL["properties"]

    def test_an_empty_name_is_kept_for_an_untitled_database(self) -> None:
        assert NotionDatabase.model_validate({"name": "  "}).name == ""

    def test_none_becomes_the_default(self) -> None:
        database = NotionDatabase.model_validate({"id": None, "name": None, "url": None, "properties": None})
        assert database == NotionDatabase.model_validate({})
        assert database.properties == {}

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "", SENotionDatabaseInvalidId),
            ("id", "  ", SENotionDatabaseInvalidId),
            ("id", 3, SENotionDatabaseInvalidId),
            ("name", 3, SENotionDatabaseInvalidName),
            ("name", True, SENotionDatabaseInvalidName),
            ("name", ["Board"], SENotionDatabaseInvalidName),
            ("url", "", SENotionDatabaseInvalidUrl),
            ("url", "  ", SENotionDatabaseInvalidUrl),
            ("url", 3, SENotionDatabaseInvalidUrl),
            ("properties", "Name", SENotionDatabaseInvalidProperties),
            ("properties", ["Name"], SENotionDatabaseInvalidProperties),
            ("properties", 3, SENotionDatabaseInvalidProperties),
            ("properties", {"": 1}, SENotionDatabaseInvalidProperties),
            ("properties", {3: 1}, SENotionDatabaseInvalidProperties),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            NotionDatabase.model_validate({**FULL, field: value})
        assert isinstance(raised.value, SEInvalidNotionDatabaseException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidNotionDatabaseException, ValidationError)):
            NotionDatabase.model_validate({**FULL, "colour": "red"})

    def test_round_trip(self) -> None:
        database = NotionDatabase.model_validate(FULL)
        assert NotionDatabase.model_validate(database.model_dump()) == database
        assert NotionDatabase.model_validate_json(database.model_dump_json()) == database

    def test_the_model_is_frozen(self) -> None:
        database = NotionDatabase.model_validate(FULL)
        with pytest.raises(ValidationError):
            database.name = "x"
