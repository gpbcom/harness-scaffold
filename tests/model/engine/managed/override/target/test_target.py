from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.engine.managed.override.layer.exception import SEOverrideLayerInvalidPath
from hscaffold.model.engine.managed.override.layer.layer import OverrideLayer
from hscaffold.model.engine.managed.override.target.exception import (
    SEOverrideTargetInvalidLayers,
    SEOverrideTargetInvalidPath,
)
from hscaffold.model.engine.managed.override.target.target import OverrideTarget


class TestOverrideTarget:
    @pytest.fixture
    def values(self) -> Dict[str, JsonValue]:
        return {"path": "a.txt", "layers": [{"path": "custom/a.txt", "hash": "sha256:" + "a" * 64}]}

    def test_defaults(self) -> None:
        assert OverrideTarget(path="a.txt").layers == []

    def test_full_valid_construction(self, values: Dict[str, JsonValue]) -> None:
        target = OverrideTarget.model_validate(values)
        assert target.path == "a.txt"
        assert target.layers == [OverrideLayer(path="custom/a.txt", hash="sha256:" + "a" * 64)]

    def test_the_path_is_stripped_and_a_layer_is_taken_as_it_is(self) -> None:
        layer = OverrideLayer(path="custom/a.txt", hash="sha256:" + "a" * 64)
        target = OverrideTarget(path="  a.txt ", layers=[layer])
        assert target.path == "a.txt"
        assert target.layers == [layer]

    def test_none_becomes_the_default(self) -> None:
        assert OverrideTarget.model_validate({"path": "a.txt", "layers": None}).layers == []

    @pytest.mark.parametrize("path", [None, "", "   ", 3, True, ["a.txt"]])
    def test_rejects_bad_values(self, path: JsonValue) -> None:
        with pytest.raises(SEOverrideTargetInvalidPath):
            OverrideTarget.model_validate({"path": path})

    @pytest.mark.parametrize("layers", ["custom/a.txt", 3, {}, {"path": "custom/a.txt"}, [1], ["a"], [None]])
    def test_bad_layers_are_refused(self, layers: JsonValue) -> None:
        with pytest.raises(SEOverrideTargetInvalidLayers):
            OverrideTarget.model_validate({"path": "a.txt", "layers": layers})

    def test_the_exception_of_a_bad_layer_is_kept(self) -> None:
        layer = {"path": "/abs.txt", "hash": "sha256:" + "a" * 64}
        with pytest.raises(SEOverrideLayerInvalidPath):
            OverrideTarget.model_validate({"path": "a.txt", "layers": [layer]})

    def test_rejects_unknown_keys(self, values: Dict[str, JsonValue]) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            OverrideTarget.model_validate(values)

    def test_round_trip(self, values: Dict[str, JsonValue]) -> None:
        target = OverrideTarget.model_validate(values)
        assert OverrideTarget.model_validate(target.model_dump()) == target
        assert OverrideTarget.model_validate_json(target.model_dump_json()) == target

    def test_the_model_is_frozen(self, values: Dict[str, JsonValue]) -> None:
        target = OverrideTarget.model_validate(values)
        with pytest.raises(ValidationError):
            target.path = "b.txt"
