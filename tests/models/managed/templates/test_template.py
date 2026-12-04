from __future__ import annotations

from pathlib import Path
from typing import Dict, Type, Union

import pytest
from pydantic import ValidationError

from hscaffold.models.managed.templates.exceptions import (
    SEInvalidTemplateException,
    SETemplateInvalidId,
    SETemplateInvalidPath,
    SETemplateInvalidVersion,
)
from hscaffold.models.managed.templates.template import Template

Values = Dict[str, Union[str, int, bool, Path, None]]


class TestTemplate:
    @pytest.fixture
    def values(self) -> Values:
        return {"id": "harness-config", "version": "1.2.0", "path": "templates/harness.yaml.j2"}

    @pytest.mark.parametrize("field", ["id", "version", "path"])
    def test_defaults(self, field: str) -> None:
        assert Template.model_fields[field].is_required()

    def test_full_valid_construction(self) -> None:
        template = Template.model_validate({"id": "  harness-config ", "version": " 1.2.0 ", "path": "  a/b.j2 "})
        assert template.id == "harness-config"
        assert template.version == "1.2.0"
        assert template.path == Path("a/b.j2")

    def test_a_path_given_as_a_path_is_kept(self, values: Values) -> None:
        values["path"] = Path("a/b.j2")
        assert Template.model_validate(values).path == Path("a/b.j2")

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("id", SETemplateInvalidId),
            ("version", SETemplateInvalidVersion),
            ("path", SETemplateInvalidPath),
        ],
    )
    def test_none_becomes_the_default(
        self, values: Values, field: str, exception: Type[SEInvalidTemplateException]
    ) -> None:
        values[field] = None
        with pytest.raises(exception):
            Template.model_validate(values)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", True, SETemplateInvalidId),
            ("id", 7, SETemplateInvalidId),
            ("id", "", SETemplateInvalidId),
            ("id", "   ", SETemplateInvalidId),
            ("version", True, SETemplateInvalidVersion),
            ("version", 7, SETemplateInvalidVersion),
            ("version", "", SETemplateInvalidVersion),
            ("version", "   ", SETemplateInvalidVersion),
            ("path", True, SETemplateInvalidPath),
            ("path", 7, SETemplateInvalidPath),
            ("path", "", SETemplateInvalidPath),
            ("path", "   ", SETemplateInvalidPath),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Values,
        field: str,
        value: Union[str, int, bool],
        exception: Type[SEInvalidTemplateException],
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            Template.model_validate(values)

    def test_rejects_unknown_keys(self, values: Values) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            Template.model_validate(values)

    def test_round_trip(self, values: Values) -> None:
        template = Template.model_validate(values)
        assert Template.model_validate(template.model_dump()) == template
        assert Template.model_validate_json(template.model_dump_json()) == template

    def test_the_model_is_frozen(self, values: Values) -> None:
        template = Template.model_validate(values)
        with pytest.raises(ValidationError):
            template.id = "other"
