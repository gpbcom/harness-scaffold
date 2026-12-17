from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.run.progress.agent.line.enums import AgentLineState
from hscaffold.model.engine.orchestrator.run.progress.agent.line.exception import (
    SEInvalidProgressAgentLineException,
    SEProgressAgentLineInvalidAgent,
    SEProgressAgentLineInvalidDoing,
    SEProgressAgentLineInvalidResult,
    SEProgressAgentLineInvalidState,
    SEProgressAgentLineInvalidTaskId,
    SEProgressAgentLineInvalidTier,
    SEProgressAgentLineInvalidTokens,
)
from hscaffold.model.engine.orchestrator.run.progress.agent.line.line import ProgressAgentLine


def valid_data() -> Dict[str, JsonValue]:
    return {"task_id": "K01", "agent": "test-writer", "state": "running", "doing": "Writing the tests."}


class TestProgressAgentLine:
    def test_defaults(self) -> None:
        line = ProgressAgentLine.model_validate(valid_data())

        assert line.tier == "-"
        assert line.result == "-"
        assert line.tokens is None

    def test_full_valid_construction(self) -> None:
        line = ProgressAgentLine.model_validate(
            {
                "task_id": " K01 ",
                "agent": " test-writer ",
                "tier": " mid ",
                "state": AgentLineState.WAITING,
                "doing": " Waiting for a slot. ",
                "result": " 3 files ",
                "tokens": 1200,
            }
        )

        assert line.task_id == "K01"
        assert line.agent == "test-writer"
        assert line.tier == "mid"
        assert line.state is AgentLineState.WAITING
        assert line.doing == "Waiting for a slot."
        assert line.result == "3 files"
        assert line.tokens == 1200

    def test_none_becomes_the_default(self) -> None:
        data = valid_data()
        data["tier"] = None
        data["result"] = None

        line = ProgressAgentLine.model_validate(data)

        assert line.tier == "-"
        assert line.result == "-"

    def test_tokens_none_stays_none_as_not_known(self) -> None:
        data = valid_data()
        data["tokens"] = None

        assert ProgressAgentLine.model_validate(data).tokens is None

    def test_zero_tokens_are_kept(self) -> None:
        data = valid_data()
        data["tokens"] = 0

        assert ProgressAgentLine.model_validate(data).tokens == 0

    @pytest.mark.parametrize("field", ["task_id", "agent", "tier", "doing", "result"])
    def test_strings_are_stripped(self, field: str) -> None:
        data = valid_data()
        data[field] = "  value  "

        assert getattr(ProgressAgentLine.model_validate(data), field) == "value"

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("task_id", "", SEProgressAgentLineInvalidTaskId),
            ("task_id", "   ", SEProgressAgentLineInvalidTaskId),
            ("task_id", 5, SEProgressAgentLineInvalidTaskId),
            ("task_id", None, SEProgressAgentLineInvalidTaskId),
            ("agent", "", SEProgressAgentLineInvalidAgent),
            ("agent", 5, SEProgressAgentLineInvalidAgent),
            ("agent", None, SEProgressAgentLineInvalidAgent),
            ("tier", "", SEProgressAgentLineInvalidTier),
            ("tier", "  ", SEProgressAgentLineInvalidTier),
            ("tier", 5, SEProgressAgentLineInvalidTier),
            ("state", "paused", SEProgressAgentLineInvalidState),
            ("state", 1, SEProgressAgentLineInvalidState),
            ("state", None, SEProgressAgentLineInvalidState),
            ("doing", "", SEProgressAgentLineInvalidDoing),
            ("doing", 5, SEProgressAgentLineInvalidDoing),
            ("doing", None, SEProgressAgentLineInvalidDoing),
            ("result", "", SEProgressAgentLineInvalidResult),
            ("result", "  ", SEProgressAgentLineInvalidResult),
            ("result", 5, SEProgressAgentLineInvalidResult),
            ("tokens", True, SEProgressAgentLineInvalidTokens),
            ("tokens", 1.5, SEProgressAgentLineInvalidTokens),
            ("tokens", -1, SEProgressAgentLineInvalidTokens),
            ("tokens", "12", SEProgressAgentLineInvalidTokens),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            ProgressAgentLine.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [
            SEProgressAgentLineInvalidAgent,
            SEProgressAgentLineInvalidDoing,
            SEProgressAgentLineInvalidResult,
            SEProgressAgentLineInvalidState,
            SEProgressAgentLineInvalidTaskId,
            SEProgressAgentLineInvalidTier,
            SEProgressAgentLineInvalidTokens,
        ],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidProgressAgentLineException)
        assert issubclass(SEInvalidProgressAgentLineException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            ProgressAgentLine.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        line = ProgressAgentLine.model_validate(valid_data())

        with pytest.raises(ValidationError):
            line.doing = "Something else."

    def test_round_trip(self) -> None:
        data = valid_data()
        data["tokens"] = 42
        line = ProgressAgentLine.model_validate(data)

        assert ProgressAgentLine.model_validate(line.model_dump(mode="json")) == line
