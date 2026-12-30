from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.ai.run.enums import AgentTool
from hscaffold.model.extension.adapter.ai.run.refusal.exception import (
    SEHookRefusalInvalidHook,
    SEHookRefusalInvalidTool,
    SEInvalidHookRefusalException,
)
from hscaffold.model.extension.adapter.ai.run.refusal.refusal import HookRefusal


class TestHookRefusal:
    @pytest.mark.parametrize("missing", ["hook", "tool"])
    def test_defaults(self, missing: str) -> None:
        data: Dict[str, JsonValue] = {"hook": "guard-git", "tool": "shell"}
        del data[missing]

        with pytest.raises(ValidationError):
            HookRefusal.model_validate(data)

    @pytest.mark.parametrize("tool", list(AgentTool))
    def test_full_valid_construction(self, tool: AgentTool) -> None:
        refusal = HookRefusal(hook="  guard-git\n", tool=tool)

        assert refusal.hook == "guard-git"
        assert refusal.tool is tool

    @pytest.mark.parametrize("tool", list(AgentTool))
    def test_a_tool_given_by_its_value_is_accepted(self, tool: AgentTool) -> None:
        refusal = HookRefusal.model_validate({"hook": "guard-git", "tool": tool.value})

        assert refusal.tool is tool

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("hook", SEHookRefusalInvalidHook), ("tool", SEHookRefusalInvalidTool)],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"hook": "guard-git", "tool": "shell", field: None}

        with pytest.raises(exception):
            HookRefusal.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("hook", "", SEHookRefusalInvalidHook),
            ("hook", "  ", SEHookRefusalInvalidHook),
            ("hook", 5, SEHookRefusalInvalidHook),
            ("hook", True, SEHookRefusalInvalidHook),
            ("hook", ["guard-git"], SEHookRefusalInvalidHook),
            ("tool", "", SEHookRefusalInvalidTool),
            ("tool", "bash", SEHookRefusalInvalidTool),
            ("tool", "Read", SEHookRefusalInvalidTool),
            ("tool", 1, SEHookRefusalInvalidTool),
            ("tool", True, SEHookRefusalInvalidTool),
            ("tool", ["read"], SEHookRefusalInvalidTool),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"hook": "guard-git", "tool": "shell", field: value}

        with pytest.raises(exception):
            HookRefusal.model_validate(data)

    @pytest.mark.parametrize("exception", [SEHookRefusalInvalidHook, SEHookRefusalInvalidTool])
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidHookRefusalException)
        assert issubclass(SEInvalidHookRefusalException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            HookRefusal.model_validate({"hook": "guard-git", "tool": "shell", "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        refusal = HookRefusal(hook="guard-git", tool=AgentTool.SHELL)

        with pytest.raises(ValidationError):
            refusal.hook = "other"

    def test_round_trip(self) -> None:
        refusal = HookRefusal(hook="guard-git", tool=AgentTool.WRITE)

        assert HookRefusal.model_validate(refusal.model_dump()) == refusal
        assert HookRefusal.model_validate_json(refusal.model_dump_json()) == refusal
