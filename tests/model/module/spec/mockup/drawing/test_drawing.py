from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.mockup.drawing.drawing import MockupDrawing
from hscaffold.model.module.spec.mockup.drawing.exception import (
    SEInvalidMockupDrawingException,
    SEMockupDrawingInvalidHtml,
)


class TestMockupDrawing:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            MockupDrawing.model_validate({})

    def test_full_valid_construction(self) -> None:
        assert MockupDrawing(html="<p>Hello</p>").html == "<p>Hello</p>"

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SEMockupDrawingInvalidHtml):
            MockupDrawing.model_validate({"html": None})

    @pytest.mark.parametrize("html", ["  <p>Hello</p>\n", "\n<!DOCTYPE html>\n<html></html>\n\n"])
    def test_the_html_is_kept_as_given(self, html: str) -> None:
        assert MockupDrawing.model_validate({"html": html}).html == html

    @pytest.mark.parametrize("bad", ["", "   ", "\n\t", 3, True, ["<p></p>"], {}])
    def test_rejects_bad_values(self, bad: JsonValue) -> None:
        with pytest.raises(SEMockupDrawingInvalidHtml):
            MockupDrawing.model_validate({"html": bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            MockupDrawing.model_validate({"html": "<p></p>", "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        drawing = MockupDrawing(html="<p></p>")
        with pytest.raises(ValidationError):
            drawing.html = "<div></div>"

    def test_the_field_exception_derives_from_the_model_base(self) -> None:
        assert issubclass(SEMockupDrawingInvalidHtml, SEInvalidMockupDrawingException)
        assert issubclass(SEInvalidMockupDrawingException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        drawing = MockupDrawing(html=" <p>Hello</p> ")
        assert MockupDrawing.model_validate(drawing.model_dump(by_alias=True)) == drawing
        assert MockupDrawing.model_validate_json(drawing.model_dump_json(by_alias=True)) == drawing
