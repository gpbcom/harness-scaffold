from __future__ import annotations

from typing import Dict, Type

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.model.core.packaging.pypi.header.exception import (
    SEInvalidMetadataHeaderException,
    SEMetadataHeaderInvalidName,
    SEMetadataHeaderInvalidValues,
)
from hscaffold.model.core.packaging.pypi.header.header import MetadataHeader


class TestMetadataHeader:
    @pytest.fixture
    def values(self) -> Dict[str, JsonValue]:
        return {"name": "Project-URL", "values": ["Homepage, https://example.org", "Issues, https://example.org/i"]}

    @pytest.mark.parametrize("field", ["name", "values"])
    def test_defaults(self, field: str) -> None:
        assert MetadataHeader.model_fields[field].is_required()

    def test_full_valid_construction(self) -> None:
        header = MetadataHeader.model_validate({"name": "  Classifier ", "values": [" b ", "a", "a"]})
        assert header.name == "Classifier"
        assert header.values == [" b ", "a", "a"]

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("name", SEMetadataHeaderInvalidName), ("values", SEMetadataHeaderInvalidValues)],
    )
    def test_none_becomes_the_default(
        self,
        values: Dict[str, JsonValue],
        field: str,
        exception: Type[SEInvalidMetadataHeaderException],
    ) -> None:
        values[field] = None
        with pytest.raises(exception):
            MetadataHeader.model_validate(values)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("name", True, SEMetadataHeaderInvalidName),
            ("name", 7, SEMetadataHeaderInvalidName),
            ("name", "", SEMetadataHeaderInvalidName),
            ("name", "   ", SEMetadataHeaderInvalidName),
            ("name", "Name:", SEMetadataHeaderInvalidName),
            ("name", "Project URL", SEMetadataHeaderInvalidName),
            ("name", "Project\tURL", SEMetadataHeaderInvalidName),
            ("name", "Project\nURL", SEMetadataHeaderInvalidName),
            ("values", True, SEMetadataHeaderInvalidValues),
            ("values", 7, SEMetadataHeaderInvalidValues),
            ("values", "Apache-2.0", SEMetadataHeaderInvalidValues),
            ("values", [], SEMetadataHeaderInvalidValues),
            ("values", ["a", 7], SEMetadataHeaderInvalidValues),
            ("values", [True], SEMetadataHeaderInvalidValues),
            ("values", [None], SEMetadataHeaderInvalidValues),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Dict[str, JsonValue],
        field: str,
        value: JsonValue,
        exception: Type[SEInvalidMetadataHeaderException],
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            MetadataHeader.model_validate(values)

    def test_rejects_unknown_keys(self, values: Dict[str, JsonValue]) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            MetadataHeader.model_validate(values)

    def test_round_trip(self, values: Dict[str, JsonValue]) -> None:
        header = MetadataHeader.model_validate(values)
        assert MetadataHeader.model_validate(header.model_dump()) == header
        assert MetadataHeader.model_validate_json(header.model_dump_json()) == header

    def test_the_model_is_frozen(self, values: Dict[str, JsonValue]) -> None:
        header = MetadataHeader.model_validate(values)
        with pytest.raises(ValidationError):
            header.name = "other"
