from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.engine.orchestrator.pack.enums import ReviewLens, StepKind
from hscaffold.model.engine.orchestrator.pack.step.exception import (
    SEInvalidWorkflowStepException,
    SEWorkflowStepFieldMisplaced,
    SEWorkflowStepInvalidLenses,
)
from hscaffold.model.engine.orchestrator.pack.step.step import WorkflowStep
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind


class TestWorkflowStepLens:
    @pytest.mark.parametrize("extra", [{}, {"lenses": None}, {"lenses": []}])
    def test_a_step_without_lenses_holds_an_empty_list(self, extra: Dict[str, JsonValue]) -> None:
        step = WorkflowStep.model_validate({"name": "review", "kind": "run-agent", "agent-kind": "reviewer", **extra})
        assert step.lenses == []

    @pytest.mark.parametrize(
        "lenses",
        [
            ["specifications"],
            ["security"],
            ["readability", "tests"],
            ["performance", "security", "specifications"],
            ["specifications", "tests", "security", "performance", "readability"],
        ],
    )
    def test_a_reviewer_step_keeps_its_distinct_lenses_in_the_given_order(self, lenses: List[str]) -> None:
        step = WorkflowStep.model_validate(
            {"name": "review", "kind": "run-agent", "agent-kind": "reviewer", "lenses": lenses}
        )
        assert step.lenses == [ReviewLens(value) for value in lenses]
        assert step.review_lenses() == step.lenses

    def test_a_reviewer_step_without_lenses_reviews_through_the_specifications_lens(self) -> None:
        step = WorkflowStep.model_validate({"name": "review", "kind": "run-agent", "agent-kind": "reviewer"})
        assert step.review_lenses() == [ReviewLens.SPECIFICATIONS]
        assert step.lenses == []

    @pytest.mark.parametrize(
        "value",
        [
            "specifications",
            {"tests": True},
            ["style"],
            ["tests", "style"],
            [1],
            [None],
            ["tests", ["security"]],
            ["tests", "tests"],
        ],
    )
    def test_bad_lenses_are_refused(self, value: JsonValue) -> None:
        data: Dict[str, JsonValue] = {
            "name": "review",
            "kind": "run-agent",
            "agent-kind": "reviewer",
            "lenses": value,
        }
        with pytest.raises(SEWorkflowStepInvalidLenses) as raised:
            WorkflowStep.model_validate(data)
        message = str(raised.value)
        assert message.startswith(f"Invalid lenses: {value!r}.")
        assert "Must be a list of distinct values among " in message
        assert "specifications, tests, security, performance, readability." in message

    @pytest.mark.parametrize("kind", [kind for kind in StepKind if kind is not StepKind.RUN_AGENT])
    def test_lenses_on_a_step_that_runs_no_agent_are_misplaced(self, kind: StepKind) -> None:
        with pytest.raises(SEWorkflowStepFieldMisplaced) as raised:
            WorkflowStep.model_validate({"name": "final-gate", "kind": kind.value, "lenses": ["tests"]})
        message = str(raised.value)
        assert "lenses" in message
        assert "final-gate" in message

    @pytest.mark.parametrize(
        "agent_kind", [None, *(kind.value for kind in AgentKind if kind is not AgentKind.REVIEWER)]
    )
    def test_lenses_on_an_agent_that_is_no_reviewer_are_misplaced(self, agent_kind: Optional[str]) -> None:
        with pytest.raises(SEWorkflowStepFieldMisplaced) as raised:
            WorkflowStep.model_validate(
                {"name": "plan-work", "kind": "run-agent", "agent-kind": agent_kind, "lenses": ["tests"]}
            )
        message = str(raised.value)
        assert "lenses" in message
        assert "plan-work" in message

    def test_the_dump_of_a_step_without_lenses_has_no_lenses_key(self) -> None:
        step = WorkflowStep.model_validate(
            {"name": "review", "kind": "run-agent", "agent-kind": "reviewer", "lenses": []}
        )
        dumped = step.model_dump(mode="json")
        assert "lenses" not in dumped
        assert WorkflowStep.model_validate(dumped) == step

    def test_the_dump_of_a_step_with_lenses_holds_their_values_and_validates_back(self) -> None:
        step = WorkflowStep.model_validate(
            {"name": "review", "kind": "run-agent", "agent-kind": "reviewer", "lenses": ["security", "tests"]}
        )
        dumped = step.model_dump(mode="json")
        assert dumped["lenses"] == ["security", "tests"]
        assert WorkflowStep.model_validate(dumped) == step

    def test_the_invalid_lenses_exception_is_an_invalid_workflow_step_exception(self) -> None:
        assert issubclass(SEWorkflowStepInvalidLenses, SEInvalidWorkflowStepException)
