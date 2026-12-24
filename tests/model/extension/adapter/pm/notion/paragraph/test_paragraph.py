from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.notion.paragraph.exception import (
    SEInvalidNotionParagraphException,
    SENotionParagraphInvalidChunks,
)
from hscaffold.model.extension.adapter.pm.notion.paragraph.paragraph import NotionParagraph

FULL = {"chunks": ["The first chunk of ", "a long paragraph."]}


class TestNotionParagraph:
    def test_defaults(self) -> None:
        with pytest.raises((SEInvalidNotionParagraphException, ValidationError)):
            NotionParagraph.model_validate({})

    def test_full_valid_construction(self) -> None:
        paragraph = NotionParagraph.model_validate({"chunks": ["first", "second"]})
        assert paragraph.chunks == ["first", "second"]
        assert NotionParagraph(chunks=["only"]).chunks == ["only"]

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SENotionParagraphInvalidChunks):
            NotionParagraph.model_validate({"chunks": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("chunks", [], SENotionParagraphInvalidChunks),
            ("chunks", "text", SENotionParagraphInvalidChunks),
            ("chunks", 3, SENotionParagraphInvalidChunks),
            ("chunks", [""], SENotionParagraphInvalidChunks),
            ("chunks", [3], SENotionParagraphInvalidChunks),
            ("chunks", ["a", ""], SENotionParagraphInvalidChunks),
            ("chunks", ["a", None], SENotionParagraphInvalidChunks),
            ("chunks", None, SENotionParagraphInvalidChunks),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            NotionParagraph.model_validate({**FULL, field: value})
        assert isinstance(raised.value, SEInvalidNotionParagraphException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidNotionParagraphException, ValidationError)):
            NotionParagraph.model_validate({**FULL, "colour": "red"})

    def test_round_trip(self) -> None:
        paragraph = NotionParagraph.model_validate(FULL)
        assert NotionParagraph.model_validate(paragraph.model_dump()) == paragraph
        assert NotionParagraph.model_validate_json(paragraph.model_dump_json()) == paragraph

    def test_the_model_is_frozen(self) -> None:
        paragraph = NotionParagraph.model_validate(FULL)
        with pytest.raises(ValidationError):
            paragraph.chunks = ["x"]
