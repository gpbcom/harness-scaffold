from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.ai.run.output.exception import (
    SEAgentOutputInvalidCostUsd,
    SEAgentOutputInvalidRateLimited,
    SEAgentOutputInvalidResult,
    SEAgentOutputInvalidText,
    SEAgentOutputInvalidTokens,
    SEInvalidAgentOutputException,
)
from hscaffold.model.extension.adapter.ai.run.output.output import AgentOutput


class TestAgentOutput:
    def test_defaults(self) -> None:
        output = AgentOutput()

        assert output.text == ""
        assert output.result is None
        assert output.tokens is None
        assert output.rate_limited is False
        assert output.cost_usd is None
        assert AgentOutput.COST_USD_MIN == 0.0

    def test_full_valid_construction(self) -> None:
        output = AgentOutput(
            text="  Done.\n",
            result={"files": ["a.py"], "count": 2, "nested": {"ok": True}},
            tokens={" sonnet ": 120, "haiku": 0},
            rate_limited=True,
            cost_usd=0.25,
        )

        assert output.text == "Done."
        assert output.result == {"files": ["a.py"], "count": 2, "nested": {"ok": True}}
        assert output.tokens == {"sonnet": 120, "haiku": 0}
        assert output.rate_limited is True
        assert output.cost_usd == 0.25

    def test_none_becomes_the_default(self) -> None:
        output = AgentOutput.model_validate(
            {"text": None, "result": None, "tokens": None, "rate_limited": None, "cost_usd": None}
        )

        assert output.text == ""
        assert output.result is None
        assert output.tokens is None
        assert output.rate_limited is False
        assert output.cost_usd is None

    def test_a_blank_text_is_accepted_and_stripped_to_empty(self) -> None:
        assert AgentOutput(text="   ").text == ""

    def test_an_empty_token_mapping_is_known_and_not_none(self) -> None:
        assert AgentOutput(tokens={}).tokens == {}

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("text", 5, SEAgentOutputInvalidText),
            ("text", ["a"], SEAgentOutputInvalidText),
            ("text", True, SEAgentOutputInvalidText),
            ("result", "text", SEAgentOutputInvalidResult),
            ("result", ["a"], SEAgentOutputInvalidResult),
            ("result", 3, SEAgentOutputInvalidResult),
            ("tokens", {"sonnet": -1}, SEAgentOutputInvalidTokens),
            ("tokens", {"sonnet": True}, SEAgentOutputInvalidTokens),
            ("tokens", {"sonnet": "5"}, SEAgentOutputInvalidTokens),
            ("tokens", {"sonnet": 1.5}, SEAgentOutputInvalidTokens),
            ("tokens", {"": 5}, SEAgentOutputInvalidTokens),
            ("tokens", {"  ": 5}, SEAgentOutputInvalidTokens),
            ("tokens", 5, SEAgentOutputInvalidTokens),
            ("tokens", ["sonnet"], SEAgentOutputInvalidTokens),
            ("rate_limited", 0, SEAgentOutputInvalidRateLimited),
            ("rate_limited", 1, SEAgentOutputInvalidRateLimited),
            ("rate_limited", "true", SEAgentOutputInvalidRateLimited),
            ("rate_limited", "", SEAgentOutputInvalidRateLimited),
            ("rate_limited", [], SEAgentOutputInvalidRateLimited),
            ("cost_usd", True, SEAgentOutputInvalidCostUsd),
            ("cost_usd", False, SEAgentOutputInvalidCostUsd),
            ("cost_usd", -1, SEAgentOutputInvalidCostUsd),
            ("cost_usd", -0.01, SEAgentOutputInvalidCostUsd),
            ("cost_usd", "1.5", SEAgentOutputInvalidCostUsd),
            ("cost_usd", [1.5], SEAgentOutputInvalidCostUsd),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {field: value}

        with pytest.raises(exception):
            AgentOutput.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [
            SEAgentOutputInvalidCostUsd,
            SEAgentOutputInvalidRateLimited,
            SEAgentOutputInvalidResult,
            SEAgentOutputInvalidText,
            SEAgentOutputInvalidTokens,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidAgentOutputException)
        assert issubclass(SEInvalidAgentOutputException, SEInvalidModelException)

    @pytest.mark.parametrize("cost", [0, 0.0, 1, 0.0042, 12.5])
    def test_a_cost_of_zero_or_more_is_kept_as_a_float(self, cost: float) -> None:
        output = AgentOutput.model_validate({"cost_usd": cost})

        assert isinstance(output.cost_usd, float)
        assert output.cost_usd == cost

    @pytest.mark.parametrize("rate_limited", [True, False])
    def test_a_boolean_rate_limit_mark_is_kept(self, rate_limited: bool) -> None:
        assert AgentOutput.model_validate({"rate_limited": rate_limited}).rate_limited is rate_limited

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            AgentOutput.model_validate({"text": "x", "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        output = AgentOutput(text="x")

        with pytest.raises(ValidationError):
            output.text = "y"

    def test_round_trip(self) -> None:
        output = AgentOutput(
            text="Done.",
            result={"n": 1, "items": ["a", None]},
            tokens={"sonnet": 7},
            rate_limited=True,
            cost_usd=1.5,
        )

        assert AgentOutput.model_validate(output.model_dump()) == output
        assert AgentOutput.model_validate_json(output.model_dump_json()) == output
