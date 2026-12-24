from __future__ import annotations

from typing import Dict, Type, Union

import pytest
from pydantic import ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.timing.total.exception import (
    SEAgentTotalInvalidAgent,
    SEAgentTotalInvalidCalls,
    SEAgentTotalInvalidDurationS,
    SEAgentTotalInvalidTokens,
    SEInvalidAgentTotalException,
)
from hscaffold.model.module.ticket.timing.total.total import AgentTotal

Value = Union[str, int, float, bool, Dict[str, Union[int, float, bool, str]], None]


class TestAgentTotal:
    @pytest.fixture
    def values(self) -> Dict[str, Value]:
        return {"agent": "worker", "calls": 2, "duration_s": 12, "tokens": {"opus": 100}}

    def test_defaults(self) -> None:
        required = {name for name, field in AgentTotal.model_fields.items() if field.is_required()}
        assert {"agent", "calls", "duration_s"} <= required

    def test_full_valid_construction(self) -> None:
        total = AgentTotal.model_validate(
            {"agent": "  worker ", "calls": 1, "duration_s": 0, "tokens": {" opus ": 10, "sonnet": 0}}
        )
        assert total.agent == "worker"
        assert total.calls == 1
        assert total.duration_s == 0
        assert total.tokens == {"opus": 10, "sonnet": 0}

    def test_none_becomes_the_default(self, values: Dict[str, Value]) -> None:
        values["tokens"] = None
        assert AgentTotal.model_validate(values).tokens is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("agent", "", SEAgentTotalInvalidAgent),
            ("agent", "   ", SEAgentTotalInvalidAgent),
            ("agent", 7, SEAgentTotalInvalidAgent),
            ("agent", True, SEAgentTotalInvalidAgent),
            ("agent", None, SEAgentTotalInvalidAgent),
            ("calls", 0, SEAgentTotalInvalidCalls),
            ("calls", -1, SEAgentTotalInvalidCalls),
            ("calls", True, SEAgentTotalInvalidCalls),
            ("calls", "2", SEAgentTotalInvalidCalls),
            ("calls", 1.5, SEAgentTotalInvalidCalls),
            ("calls", None, SEAgentTotalInvalidCalls),
            ("duration_s", -1, SEAgentTotalInvalidDurationS),
            ("duration_s", True, SEAgentTotalInvalidDurationS),
            ("duration_s", False, SEAgentTotalInvalidDurationS),
            ("duration_s", "12", SEAgentTotalInvalidDurationS),
            ("duration_s", 1.5, SEAgentTotalInvalidDurationS),
            ("duration_s", None, SEAgentTotalInvalidDurationS),
            ("tokens", "many", SEAgentTotalInvalidTokens),
            ("tokens", 7, SEAgentTotalInvalidTokens),
            ("tokens", {"opus": -1}, SEAgentTotalInvalidTokens),
            ("tokens", {"opus": True}, SEAgentTotalInvalidTokens),
            ("tokens", {"opus": "10"}, SEAgentTotalInvalidTokens),
            ("tokens", {"opus": 1.5}, SEAgentTotalInvalidTokens),
            ("tokens", {"": 10}, SEAgentTotalInvalidTokens),
            ("tokens", {"   ": 10}, SEAgentTotalInvalidTokens),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Dict[str, Value],
        field: str,
        value: Value,
        exception: Type[SEInvalidAgentTotalException],
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            AgentTotal.model_validate(values)

    def test_rejects_unknown_keys(self, values: Dict[str, Value]) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            AgentTotal.model_validate(values)

    def test_round_trip(self, values: Dict[str, Value]) -> None:
        total = AgentTotal.model_validate(values)
        assert AgentTotal.model_validate(total.model_dump()) == total
        assert AgentTotal.model_validate_json(total.model_dump_json()) == total

    def test_an_agent_that_used_no_token_keeps_an_empty_dictionary(self, values: Dict[str, Value]) -> None:
        values["tokens"] = {}
        assert AgentTotal.model_validate(values).tokens == {}

    def test_the_model_is_frozen(self, values: Dict[str, Value]) -> None:
        total = AgentTotal.model_validate(values)
        with pytest.raises(ValidationError):
            total.calls = 3

    def test_the_model_exception_subclasses_the_invalid_model_root(self) -> None:
        assert issubclass(SEInvalidAgentTotalException, SEInvalidModelException)

    @pytest.mark.parametrize(
        "exception",
        [
            SEAgentTotalInvalidAgent,
            SEAgentTotalInvalidCalls,
            SEAgentTotalInvalidDurationS,
            SEAgentTotalInvalidTokens,
        ],
    )
    def test_every_field_exception_is_an_error_of_the_model(
        self, exception: Type[SEInvalidAgentTotalException]
    ) -> None:
        assert issubclass(exception, SEInvalidAgentTotalException)
