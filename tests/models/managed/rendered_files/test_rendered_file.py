from __future__ import annotations

from typing import Dict, Type, Union

import pytest
from pydantic import ValidationError

from hscaffold.models.managed.rendered_files.exceptions import (
    SEInvalidRenderedFileException,
    SERenderedFileInvalidTemplateId,
    SERenderedFileInvalidTemplateVersion,
    SERenderedFileInvalidText,
)
from hscaffold.models.managed.rendered_files.rendered_file import RenderedFile

Values = Dict[str, Union[str, int, bool, None]]


class TestRenderedFile:
    @pytest.fixture
    def values(self) -> Values:
        return {"text": "key: value\n", "template_id": "harness-config", "template_version": "1.2.0"}

    @pytest.mark.parametrize("field", ["text", "template_id", "template_version"])
    def test_defaults(self, field: str) -> None:
        assert RenderedFile.model_fields[field].is_required()

    def test_full_valid_construction(self) -> None:
        rendered = RenderedFile.model_validate(
            {"text": "  body\r\n", "template_id": "  harness-config ", "template_version": " 1.2.0 "}
        )
        assert rendered.text == "  body\r\n"
        assert rendered.template_id == "harness-config"
        assert rendered.template_version == "1.2.0"

    @pytest.mark.parametrize("text", ["", "  lead", "trail  ", "\n", "a\r\nb\r\n", "  \n  "])
    def test_the_text_is_kept_byte_for_byte(self, values: Values, text: str) -> None:
        values["text"] = text
        assert RenderedFile.model_validate(values).text == text

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("text", SERenderedFileInvalidText),
            ("template_id", SERenderedFileInvalidTemplateId),
            ("template_version", SERenderedFileInvalidTemplateVersion),
        ],
    )
    def test_none_becomes_the_default(
        self, values: Values, field: str, exception: Type[SEInvalidRenderedFileException]
    ) -> None:
        values[field] = None
        with pytest.raises(exception):
            RenderedFile.model_validate(values)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("text", True, SERenderedFileInvalidText),
            ("text", 7, SERenderedFileInvalidText),
            ("template_id", True, SERenderedFileInvalidTemplateId),
            ("template_id", 7, SERenderedFileInvalidTemplateId),
            ("template_id", "", SERenderedFileInvalidTemplateId),
            ("template_id", "   ", SERenderedFileInvalidTemplateId),
            ("template_version", True, SERenderedFileInvalidTemplateVersion),
            ("template_version", 7, SERenderedFileInvalidTemplateVersion),
            ("template_version", "", SERenderedFileInvalidTemplateVersion),
            ("template_version", "   ", SERenderedFileInvalidTemplateVersion),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Values,
        field: str,
        value: Union[str, int, bool],
        exception: Type[SEInvalidRenderedFileException],
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            RenderedFile.model_validate(values)

    def test_rejects_unknown_keys(self, values: Values) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            RenderedFile.model_validate(values)

    def test_round_trip(self, values: Values) -> None:
        values["text"] = "  a\r\nb  "
        rendered = RenderedFile.model_validate(values)
        assert RenderedFile.model_validate(rendered.model_dump()) == rendered
        assert RenderedFile.model_validate_json(rendered.model_dump_json()) == rendered

    def test_the_model_is_frozen(self, values: Values) -> None:
        rendered = RenderedFile.model_validate(values)
        with pytest.raises(ValidationError):
            rendered.text = "other"
