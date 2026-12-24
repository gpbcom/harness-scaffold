from __future__ import annotations

from typing import Dict, Type

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.model.core.packaging.pypi.script.exception import (
    SEConsoleScriptInvalidName,
    SEConsoleScriptInvalidTarget,
    SEInvalidConsoleScriptException,
)
from hscaffold.model.core.packaging.pypi.script.script import ConsoleScript


class TestConsoleScript:
    @pytest.fixture
    def values(self) -> Dict[str, JsonValue]:
        return {"name": "hscaffold", "target": "hscaffold.command.hscaffold:HscaffoldCommand.main"}

    @pytest.mark.parametrize("field", ["name", "target"])
    def test_defaults(self, field: str) -> None:
        assert ConsoleScript.model_fields[field].is_required()

    def test_full_valid_construction(self) -> None:
        script = ConsoleScript.model_validate({"name": "  hscaffold ", "target": " a.b:C.main  "})
        assert script.name == "hscaffold"
        assert script.target == "a.b:C.main"

    @pytest.mark.parametrize("target", ["other.module:main", "no-colon", "two words"])
    def test_a_target_of_any_shape_is_accepted(self, values: Dict[str, JsonValue], target: str) -> None:
        values["target"] = target
        assert ConsoleScript.model_validate(values).target == target

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("name", SEConsoleScriptInvalidName), ("target", SEConsoleScriptInvalidTarget)],
    )
    def test_none_becomes_the_default(
        self,
        values: Dict[str, JsonValue],
        field: str,
        exception: Type[SEInvalidConsoleScriptException],
    ) -> None:
        values[field] = None
        with pytest.raises(exception):
            ConsoleScript.model_validate(values)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("name", True, SEConsoleScriptInvalidName),
            ("name", 7, SEConsoleScriptInvalidName),
            ("name", "", SEConsoleScriptInvalidName),
            ("name", "   ", SEConsoleScriptInvalidName),
            ("target", True, SEConsoleScriptInvalidTarget),
            ("target", 7, SEConsoleScriptInvalidTarget),
            ("target", "", SEConsoleScriptInvalidTarget),
            ("target", "   ", SEConsoleScriptInvalidTarget),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Dict[str, JsonValue],
        field: str,
        value: JsonValue,
        exception: Type[SEInvalidConsoleScriptException],
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            ConsoleScript.model_validate(values)

    def test_rejects_unknown_keys(self, values: Dict[str, JsonValue]) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            ConsoleScript.model_validate(values)

    def test_round_trip(self, values: Dict[str, JsonValue]) -> None:
        script = ConsoleScript.model_validate(values)
        assert ConsoleScript.model_validate(script.model_dump()) == script
        assert ConsoleScript.model_validate_json(script.model_dump_json()) == script

    def test_the_model_is_frozen(self, values: Dict[str, JsonValue]) -> None:
        script = ConsoleScript.model_validate(values)
        with pytest.raises(ValidationError):
            script.name = "other"
