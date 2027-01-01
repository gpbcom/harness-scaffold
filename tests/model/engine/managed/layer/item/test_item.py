from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type, Union

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.entry.value.value import JsonEntry
from hscaffold.model.engine.managed.layer.item.exception import (
    SEInvalidPackItemException,
    SEPackItemInvalidFields,
    SEPackItemInvalidKey,
    SEPackItemInvalidOrigin,
)
from hscaffold.model.engine.managed.layer.item.item import PackItem


class TestPackItem:
    @staticmethod
    def _data() -> Dict[str, JsonValue]:
        return {"key": "build", "fields": {"tier": "standard"}, "origin": "default"}

    def test_defaults(self) -> None:
        assert all(field.is_required() for field in PackItem.model_fields.values())

    def test_full_valid_construction(self) -> None:
        item = PackItem.model_validate(
            {"key": "build", "fields": {"tier": "standard", "lenses": ["security"]}, "origin": "default"}
        )

        assert item.key == "build"
        assert item.fields == [
            JsonEntry(key="tier", value="standard"),
            JsonEntry(key="lenses", value=["security"]),
        ]
        assert item.origin == "default"

    def test_the_key_and_the_origin_are_stripped(self) -> None:
        item = PackItem.model_validate({"key": "  build ", "fields": {}, "origin": " default\n"})

        assert item.key == "build"
        assert item.fields == []
        assert item.origin == "default"

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("key", SEPackItemInvalidKey),
            ("fields", SEPackItemInvalidFields),
            ("origin", SEPackItemInvalidOrigin),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        data = self._data()
        data[field] = None

        with pytest.raises(exception):
            PackItem.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("key", "", SEPackItemInvalidKey),
            ("key", "   ", SEPackItemInvalidKey),
            ("key", 5, SEPackItemInvalidKey),
            ("key", True, SEPackItemInvalidKey),
            ("fields", "x", SEPackItemInvalidFields),
            ("fields", 5, SEPackItemInvalidFields),
            ("fields", ["a"], SEPackItemInvalidFields),
            ("fields", {1: "a"}, SEPackItemInvalidFields),
            ("fields", [5], SEPackItemInvalidFields),
            ("fields", [{"key": "a", "value": 1}, {"key": "a", "value": 2}], SEPackItemInvalidFields),
            ("origin", "", SEPackItemInvalidOrigin),
            ("origin", "   ", SEPackItemInvalidOrigin),
            ("origin", 5, SEPackItemInvalidOrigin),
            ("origin", True, SEPackItemInvalidOrigin),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = self._data()
        data[field] = value

        with pytest.raises(exception):
            PackItem.model_validate(data)

    @pytest.mark.parametrize("exception", [SEPackItemInvalidFields, SEPackItemInvalidKey, SEPackItemInvalidOrigin])
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidPackItemException)
        assert issubclass(SEInvalidPackItemException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            PackItem.model_validate({**self._data(), "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        item = PackItem.model_validate(self._data())

        with pytest.raises(ValidationError):
            item.key = "other"

    def test_round_trip(self) -> None:
        item = PackItem.model_validate(
            {"key": "build", "fields": {"limits": {"rounds": 2}, "lenses": ["a"]}, "origin": "default"}
        )

        assert PackItem.model_validate(item.model_dump()) == item
        assert PackItem.model_validate_json(item.model_dump_json()) == item

    @pytest.mark.parametrize(
        "fields",
        [
            {"tier": "standard", "limits": {"rounds": 2}},
            [JsonEntry(key="tier", value="standard"), JsonEntry(key="limits", value={"rounds": 2})],
            [{"key": "tier", "value": "standard"}, {"key": "limits", "value": {"rounds": 2}}],
        ],
    )
    def test_fields_are_read_from_a_mapping_or_from_entries(
        self, fields: Union[Dict[str, JsonValue], List[JsonEntry], List[Dict[str, JsonValue]]]
    ) -> None:
        item = PackItem.model_validate({**self._data(), "fields": fields})

        assert item.fields == [
            JsonEntry(key="tier", value="standard"),
            JsonEntry(key="limits", value={"rounds": 2}),
        ]

    def test_fields_are_written_as_the_mapping_in_their_order(self) -> None:
        item = PackItem.model_validate(
            {"key": "build", "fields": {"tier": "standard", "lenses": ["a"]}, "origin": "default"}
        )

        dumped: Dict[str, JsonValue] = item.model_dump(mode="json", by_alias=True)

        assert dumped["fields"] == {"tier": "standard", "lenses": ["a"]}
        assert item.model_dump()["fields"] == {"tier": "standard", "lenses": ["a"]}
        assert item.model_dump_json() == (
            '{"key":"build","fields":{"tier":"standard","lenses":["a"]},"origin":"default"}'
        )
