from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.notion.page.exception import (
    SEInvalidNotionPageException,
    SENotionPageInvalidArchived,
    SENotionPageInvalidId,
    SENotionPageInvalidProperties,
    SENotionPageInvalidUrl,
)
from hscaffold.model.extension.adapter.pm.notion.page.page import NotionPage

FULL = {
    "id": "p1",
    "url": "https://example.com/p1",
    "archived": True,
    "properties": {"Name": {"type": "title", "title": [{"plain_text": "Models"}]}},
}


class TestNotionPage:
    def test_defaults(self) -> None:
        page = NotionPage.model_validate({})
        assert page.id is None
        assert page.url is None
        assert page.archived is False
        assert page.properties == {}

    def test_full_valid_construction(self) -> None:
        page = NotionPage.model_validate({**FULL, "id": " p1 ", "url": " https://example.com/p1 "})
        assert page.id == "p1"
        assert page.url == "https://example.com/p1"
        assert page.archived is True
        assert page.properties == FULL["properties"]

    def test_none_becomes_the_default(self) -> None:
        page = NotionPage.model_validate({"id": None, "url": None, "archived": None, "properties": None})
        assert page == NotionPage.model_validate({})
        assert page.archived is False
        assert page.properties == {}

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "", SENotionPageInvalidId),
            ("id", "  ", SENotionPageInvalidId),
            ("id", 3, SENotionPageInvalidId),
            ("url", "", SENotionPageInvalidUrl),
            ("url", "  ", SENotionPageInvalidUrl),
            ("url", 3, SENotionPageInvalidUrl),
            ("archived", 1, SENotionPageInvalidArchived),
            ("archived", 0, SENotionPageInvalidArchived),
            ("archived", "yes", SENotionPageInvalidArchived),
            ("properties", "Name", SENotionPageInvalidProperties),
            ("properties", ["Name"], SENotionPageInvalidProperties),
            ("properties", 3, SENotionPageInvalidProperties),
            ("properties", {"": 1}, SENotionPageInvalidProperties),
            ("properties", {3: 1}, SENotionPageInvalidProperties),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            NotionPage.model_validate({**FULL, field: value})
        assert isinstance(raised.value, SEInvalidNotionPageException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidNotionPageException, ValidationError)):
            NotionPage.model_validate({**FULL, "colour": "red"})

    def test_round_trip(self) -> None:
        page = NotionPage.model_validate(FULL)
        assert NotionPage.model_validate(page.model_dump()) == page
        assert NotionPage.model_validate_json(page.model_dump_json()) == page

    def test_the_model_is_frozen(self) -> None:
        page = NotionPage.model_validate(FULL)
        with pytest.raises(ValidationError):
            page.archived = False
