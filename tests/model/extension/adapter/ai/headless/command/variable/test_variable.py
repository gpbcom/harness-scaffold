from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.ai.headless.command.variable.exception import (
    SEEnvironmentVariableInvalidName,
    SEEnvironmentVariableInvalidValue,
    SEInvalidEnvironmentVariableException,
)
from hscaffold.model.extension.adapter.ai.headless.command.variable.variable import EnvironmentVariable


class TestEnvironmentVariable:
    def test_defaults(self) -> None:
        # Neither field has a default.
        with pytest.raises((SEInvalidEnvironmentVariableException, ValidationError)):
            EnvironmentVariable.model_validate({})

    def test_full_valid_construction(self) -> None:
        variable = EnvironmentVariable(name=" CLAUDE_MODE ", value="  a=b \n")

        assert variable.name == " CLAUDE_MODE "
        assert variable.value == "  a=b \n"

    def test_an_empty_value_is_accepted(self) -> None:
        assert EnvironmentVariable(name="EMPTY", value="").value == ""

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("name", SEEnvironmentVariableInvalidName), ("value", SEEnvironmentVariableInvalidValue)],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        # There is no default, so None is refused.
        data: Dict[str, JsonValue] = {"name": "A", "value": "b", field: None}

        with pytest.raises(exception):
            EnvironmentVariable.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("name", "", SEEnvironmentVariableInvalidName),
            ("name", "A=B", SEEnvironmentVariableInvalidName),
            ("name", 3, SEEnvironmentVariableInvalidName),
            ("name", True, SEEnvironmentVariableInvalidName),
            ("value", 3, SEEnvironmentVariableInvalidValue),
            ("value", True, SEEnvironmentVariableInvalidValue),
            ("value", ["a"], SEEnvironmentVariableInvalidValue),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"name": "A", "value": "b", field: value}

        with pytest.raises(exception):
            EnvironmentVariable.model_validate(data)

    @pytest.mark.parametrize("exception", [SEEnvironmentVariableInvalidName, SEEnvironmentVariableInvalidValue])
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidEnvironmentVariableException)
        assert issubclass(SEInvalidEnvironmentVariableException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            EnvironmentVariable.model_validate({"name": "A", "value": "b", "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        variable = EnvironmentVariable(name="A", value="b")

        with pytest.raises(ValidationError):
            variable.value = "c"

    def test_round_trip(self) -> None:
        variable = EnvironmentVariable(name="A", value="b")

        assert EnvironmentVariable.model_validate(variable.model_dump()) == variable
        assert EnvironmentVariable.model_validate_json(variable.model_dump_json()) == variable
