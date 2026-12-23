from __future__ import annotations

from typing import Dict, Type, Union

import pytest
from pydantic import ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.timing.step.exception import (
    SEAgentStepInvalidAgent,
    SEAgentStepInvalidCallId,
    SEAgentStepInvalidModel,
    SEAgentStepInvalidProvider,
    SEAgentStepInvalidReasoning,
    SEAgentStepInvalidTask,
    SEAgentStepInvalidTurns,
    SEInvalidAgentStepException,
)
from hscaffold.model.module.ticket.timing.step.step import AgentStep

Value = Union[str, int, float, bool, None]


class TestAgentStep:
    @pytest.fixture
    def values(self) -> Dict[str, Value]:
        return {"call-id": "call-1", "task": "K01", "agent": "implementer"}

    def test_defaults(self, values: Dict[str, Value]) -> None:
        step = AgentStep.model_validate(values)
        assert step.provider is None
        assert step.model is None
        assert step.reasoning is None
        assert step.turns is None

    def test_full_valid_construction(self, values: Dict[str, Value]) -> None:
        values["call-id"] = "  call-1 "
        values["task"] = " K01  "
        values["agent"] = " implementer "
        values["provider"] = " anthropic "
        values["model"] = "  opus"
        values["reasoning"] = "high  "
        values["turns"] = 12
        step = AgentStep.model_validate(values)
        assert step.call_id == "call-1"
        assert step.task == "K01"
        assert step.agent == "implementer"
        assert step.provider == "anthropic"
        assert step.model == "opus"
        assert step.reasoning == "high"
        assert step.turns == 12

    @pytest.mark.parametrize("field", ["provider", "model", "reasoning", "turns"])
    def test_none_becomes_the_default(self, values: Dict[str, Value], field: str) -> None:
        values[field] = None
        assert getattr(AgentStep.model_validate(values), field) is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("call-id", "", SEAgentStepInvalidCallId),
            ("call-id", "   ", SEAgentStepInvalidCallId),
            ("call-id", 7, SEAgentStepInvalidCallId),
            ("call-id", True, SEAgentStepInvalidCallId),
            ("call-id", None, SEAgentStepInvalidCallId),
            ("task", "", SEAgentStepInvalidTask),
            ("task", "   ", SEAgentStepInvalidTask),
            ("task", 7, SEAgentStepInvalidTask),
            ("task", None, SEAgentStepInvalidTask),
            ("agent", "", SEAgentStepInvalidAgent),
            ("agent", "   ", SEAgentStepInvalidAgent),
            ("agent", 7, SEAgentStepInvalidAgent),
            ("agent", None, SEAgentStepInvalidAgent),
            ("provider", "", SEAgentStepInvalidProvider),
            ("provider", "   ", SEAgentStepInvalidProvider),
            ("provider", 7, SEAgentStepInvalidProvider),
            ("provider", True, SEAgentStepInvalidProvider),
            ("model", "", SEAgentStepInvalidModel),
            ("model", "   ", SEAgentStepInvalidModel),
            ("model", 7, SEAgentStepInvalidModel),
            ("model", True, SEAgentStepInvalidModel),
            ("reasoning", "", SEAgentStepInvalidReasoning),
            ("reasoning", "   ", SEAgentStepInvalidReasoning),
            ("reasoning", 7, SEAgentStepInvalidReasoning),
            ("reasoning", True, SEAgentStepInvalidReasoning),
            ("turns", -1, SEAgentStepInvalidTurns),
            ("turns", True, SEAgentStepInvalidTurns),
            ("turns", False, SEAgentStepInvalidTurns),
            ("turns", 1.5, SEAgentStepInvalidTurns),
            ("turns", "3", SEAgentStepInvalidTurns),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Dict[str, Value],
        field: str,
        value: Value,
        exception: Type[SEInvalidAgentStepException],
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            AgentStep.model_validate(values)

    def test_rejects_unknown_keys(self, values: Dict[str, Value]) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            AgentStep.model_validate(values)

    def test_round_trip(self, values: Dict[str, Value]) -> None:
        values["provider"] = "anthropic"
        values["model"] = "opus"
        values["reasoning"] = "high"
        values["turns"] = 12
        step = AgentStep.model_validate(values)
        dumped = step.model_dump()
        assert "call-id" in dumped
        assert AgentStep.model_validate(dumped) == step
        assert AgentStep.model_validate_json(step.model_dump_json()) == step

    def test_zero_turns_are_kept(self, values: Dict[str, Value]) -> None:
        values["turns"] = 0
        assert AgentStep.model_validate(values).turns == 0

    @pytest.mark.parametrize("missing", ["call-id", "task", "agent"])
    def test_a_missing_required_field_is_refused(self, values: Dict[str, Value], missing: str) -> None:
        del values[missing]
        with pytest.raises(ValidationError):
            AgentStep.model_validate(values)

    def test_a_field_name_with_an_underscore_is_refused(self, values: Dict[str, Value]) -> None:
        values["call_id"] = values.pop("call-id")
        with pytest.raises(ValidationError):
            AgentStep.model_validate(values)

    def test_the_model_is_frozen(self, values: Dict[str, Value]) -> None:
        step = AgentStep.model_validate(values)
        with pytest.raises(ValidationError):
            step.task = "K02"

    def test_the_model_exception_subclasses_the_invalid_model_root(self) -> None:
        assert issubclass(SEInvalidAgentStepException, SEInvalidModelException)

    @pytest.mark.parametrize(
        "exception",
        [
            SEAgentStepInvalidAgent,
            SEAgentStepInvalidCallId,
            SEAgentStepInvalidModel,
            SEAgentStepInvalidProvider,
            SEAgentStepInvalidReasoning,
            SEAgentStepInvalidTask,
            SEAgentStepInvalidTurns,
        ],
    )
    def test_every_field_exception_is_an_error_of_the_model(self, exception: Type[SEInvalidAgentStepException]) -> None:
        assert isinstance(exception("Invalid field: 'x'.", "Must be valid."), SEInvalidAgentStepException)
