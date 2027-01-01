from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type, Union

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.entry.value.value import JsonEntry
from hscaffold.model.engine.managed.layer.change.change import LayerChange
from hscaffold.model.engine.managed.layer.change.exception import (
    SEInvalidLayerChangeException,
    SELayerChangeInvalidAfter,
    SELayerChangeInvalidFields,
    SELayerChangeInvalidKey,
    SELayerChangeInvalidOperation,
    SELayerChangeInvalidReason,
)
from hscaffold.model.engine.managed.layer.enums import LayerOperation


class TestLayerChange:
    def test_defaults(self) -> None:
        change = LayerChange(operation=LayerOperation.REMOVE, key="review")

        assert change.after is None
        assert change.fields == []
        assert change.reason is None

    def test_full_valid_construction(self) -> None:
        change = LayerChange.model_validate(
            {"operation": "add", "key": "  lint ", "after": "build", "fields": {"tier": "low", "rounds": 2}}
        )

        assert change.operation is LayerOperation.ADD
        assert change.key == "lint"
        assert change.after == "build"
        assert change.fields == [JsonEntry(key="tier", value="low"), JsonEntry(key="rounds", value=2)]
        assert change.reason is None

    def test_none_becomes_the_default(self) -> None:
        change = LayerChange.model_validate(
            {"operation": "remove", "key": "review", "after": None, "fields": None, "reason": None}
        )

        assert change == LayerChange(operation=LayerOperation.REMOVE, key="review")

    @pytest.mark.parametrize(
        ("document", "error"),
        [
            ({"operation": "rename", "key": "a"}, SELayerChangeInvalidOperation),
            ({"operation": None, "key": "a"}, SELayerChangeInvalidOperation),
            ({"operation": 5, "key": "a"}, SELayerChangeInvalidOperation),
            ({"operation": "remove", "key": ""}, SELayerChangeInvalidKey),
            ({"operation": "remove", "key": "   "}, SELayerChangeInvalidKey),
            ({"operation": "remove", "key": None}, SELayerChangeInvalidKey),
            ({"operation": "remove", "key": 5}, SELayerChangeInvalidKey),
            ({"operation": "add", "key": "a", "after": 5, "fields": {"b": 1}}, SELayerChangeInvalidAfter),
            ({"operation": "change", "key": "a", "after": "b", "fields": {"c": 1}}, SELayerChangeInvalidAfter),
            ({"operation": "replace", "key": "a", "after": "b", "fields": {"c": 1}}, SELayerChangeInvalidAfter),
            ({"operation": "append", "key": "a", "after": "b", "fields": {"c": "d"}}, SELayerChangeInvalidAfter),
            ({"operation": "remove", "key": "a", "after": "b"}, SELayerChangeInvalidAfter),
            ({"operation": "off", "key": "a", "after": "b", "reason": "Unused."}, SELayerChangeInvalidAfter),
            ({"operation": "change", "key": "a", "fields": ["b"]}, SELayerChangeInvalidFields),
            ({"operation": "change", "key": "a", "fields": "b"}, SELayerChangeInvalidFields),
            ({"operation": "change", "key": "a", "fields": {1: "b"}}, SELayerChangeInvalidFields),
            ({"operation": "change", "key": "a", "fields": 5}, SELayerChangeInvalidFields),
            ({"operation": "change", "key": "a", "fields": []}, SELayerChangeInvalidFields),
            (
                {"operation": "change", "key": "a", "fields": [{"key": "b", "value": 1}, {"key": "b", "value": 2}]},
                SELayerChangeInvalidFields,
            ),
            ({"operation": "remove", "key": "a", "fields": [{"key": "b", "value": 1}]}, SELayerChangeInvalidFields),
            ({"operation": "add", "key": "a"}, SELayerChangeInvalidFields),
            ({"operation": "replace", "key": "a"}, SELayerChangeInvalidFields),
            ({"operation": "change", "key": "a", "fields": {}}, SELayerChangeInvalidFields),
            ({"operation": "append", "key": "a", "fields": None}, SELayerChangeInvalidFields),
            ({"operation": "remove", "key": "a", "fields": {"b": 1}}, SELayerChangeInvalidFields),
            ({"operation": "off", "key": "a", "fields": {"b": 1}, "reason": "Unused."}, SELayerChangeInvalidFields),
            ({"operation": "off", "key": "a"}, SELayerChangeInvalidReason),
            ({"operation": "off", "key": "a", "reason": "  "}, SELayerChangeInvalidReason),
            ({"operation": "off", "key": "a", "reason": 5}, SELayerChangeInvalidReason),
            ({"operation": "remove", "key": "a", "reason": "Unused."}, SELayerChangeInvalidReason),
            ({"operation": "change", "key": "a", "fields": {"b": 1}, "reason": "Why."}, SELayerChangeInvalidReason),
        ],
    )
    def test_rejects_bad_values(
        self, document: Dict[str, JsonValue], error: Type[SEInvalidLayerChangeException]
    ) -> None:
        with pytest.raises(error):
            LayerChange.model_validate(document)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            LayerChange.model_validate({"operation": "remove", "key": "a", "colour": "red"})

    def test_round_trip(self) -> None:
        change = LayerChange.model_validate(
            {"operation": "add", "key": "lint", "after": "build", "fields": {"tier": "low"}}
        )

        dumped: Dict[str, JsonValue] = change.model_dump(mode="json")

        assert dumped["operation"] == "add"
        assert dumped["fields"] == {"tier": "low"}
        assert LayerChange.model_validate(dumped) == change
        assert LayerChange.model_validate_json(change.model_dump_json()) == change

    @pytest.mark.parametrize(
        "fields",
        [
            {"tier": "low", "limits": {"rounds": 2}},
            [JsonEntry(key="tier", value="low"), JsonEntry(key="limits", value={"rounds": 2})],
            [{"key": "tier", "value": "low"}, {"key": "limits", "value": {"rounds": 2}}],
        ],
    )
    def test_fields_are_read_from_a_mapping_or_from_entries(
        self, fields: Union[Dict[str, JsonValue], List[JsonEntry], List[Dict[str, JsonValue]]]
    ) -> None:
        change = LayerChange.model_validate({"operation": "change", "key": "a", "fields": fields})

        assert change.fields == [JsonEntry(key="tier", value="low"), JsonEntry(key="limits", value={"rounds": 2})]

    def test_fields_are_written_as_the_mapping_in_their_order(self) -> None:
        change = LayerChange.model_validate(
            {"operation": "add", "key": "lint", "after": "build", "fields": {"tier": "low", "lenses": ["a"]}}
        )

        dumped: Dict[str, JsonValue] = change.model_dump(mode="json", by_alias=True)

        assert dumped["fields"] == {"tier": "low", "lenses": ["a"]}
        assert change.model_dump()["fields"] == {"tier": "low", "lenses": ["a"]}
        assert change.model_dump_json() == (
            '{"operation":"add","key":"lint","after":"build","fields":{"tier":"low","lenses":["a"]},"reason":null}'
        )

    @pytest.mark.parametrize("operation", ["add", "append", "change", "replace"])
    def test_an_operation_that_writes_takes_fields(self, operation: str) -> None:
        change = LayerChange.model_validate({"operation": operation, "key": "a", "fields": {"instructions": "Read."}})

        assert change.fields == [JsonEntry(key="instructions", value="Read.")]

    def test_off_takes_a_stripped_reason(self) -> None:
        change = LayerChange(operation=LayerOperation.OFF, key="TKT-1", reason="  Not used here. ")

        assert change.reason == "Not used here."
        assert change.fields == []

    def test_a_change_cannot_be_changed_after_construction(self) -> None:
        change = LayerChange(operation=LayerOperation.REMOVE, key="a")

        with pytest.raises(ValidationError):
            change.key = "b"

    @pytest.mark.parametrize(
        "error",
        [
            SELayerChangeInvalidAfter,
            SELayerChangeInvalidFields,
            SELayerChangeInvalidKey,
            SELayerChangeInvalidOperation,
            SELayerChangeInvalidReason,
        ],
    )
    def test_each_exception_is_an_invalid_model_exception(self, error: Type[SEInvalidLayerChangeException]) -> None:
        assert issubclass(error, SEInvalidLayerChangeException)
        assert issubclass(SEInvalidLayerChangeException, SEInvalidModelException)
