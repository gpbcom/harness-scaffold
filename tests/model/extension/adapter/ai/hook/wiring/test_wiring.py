from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.ai.hook.wiring.exception import (
    SEHookWiringInvalidEvent,
    SEHookWiringInvalidMatcher,
    SEInvalidHookWiringException,
)
from hscaffold.model.extension.adapter.ai.hook.wiring.wiring import HookWiring


def valid_data() -> Dict[str, JsonValue]:
    return {"event": "PreToolUse", "matcher": "Bash"}


class TestHookWiring:
    def test_defaults(self) -> None:
        wiring = HookWiring(event="PreToolUse")

        assert wiring.event == "PreToolUse"
        assert wiring.matcher is None

    def test_full_valid_construction(self) -> None:
        wiring = HookWiring(event="  PreToolUse ", matcher=" Edit|Write ")

        assert wiring.event == "PreToolUse"
        assert wiring.matcher == "Edit|Write"

    def test_none_becomes_the_default(self) -> None:
        wiring = HookWiring.model_validate({"event": "Stop", "matcher": None})

        assert wiring.matcher is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("event", "", SEHookWiringInvalidEvent),
            ("event", "   ", SEHookWiringInvalidEvent),
            ("event", 5, SEHookWiringInvalidEvent),
            ("event", True, SEHookWiringInvalidEvent),
            ("event", None, SEHookWiringInvalidEvent),
            ("matcher", "", SEHookWiringInvalidMatcher),
            ("matcher", "   ", SEHookWiringInvalidMatcher),
            ("matcher", 5, SEHookWiringInvalidMatcher),
            ("matcher", False, SEHookWiringInvalidMatcher),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception) as raised:
            HookWiring.model_validate(data)
        assert isinstance(raised.value, SEInvalidHookWiringException)

    def test_every_exception_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEInvalidHookWiringException, SEInvalidModelException)
        assert issubclass(SEHookWiringInvalidEvent, SEInvalidHookWiringException)
        assert issubclass(SEHookWiringInvalidMatcher, SEInvalidHookWiringException)

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            HookWiring.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        wiring = HookWiring.model_validate(valid_data())

        with pytest.raises(ValidationError):
            wiring.event = "Stop"

    def test_round_trip(self) -> None:
        wiring = HookWiring.model_validate(valid_data())

        assert HookWiring.model_validate(wiring.model_dump()) == wiring
        assert HookWiring.model_validate_json(wiring.model_dump_json()) == wiring
