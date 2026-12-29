from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.pack.enums import StepKind
from hscaffold.model.engine.orchestrator.pack.step.exception import (
    SEInvalidWorkflowStepException,
    SEWorkflowStepFieldMisplaced,
    SEWorkflowStepInvalidAgentKind,
    SEWorkflowStepInvalidCapabilities,
    SEWorkflowStepInvalidKind,
    SEWorkflowStepInvalidMaxAgents,
    SEWorkflowStepInvalidMaxTurns,
    SEWorkflowStepInvalidName,
    SEWorkflowStepInvalidReasoning,
    SEWorkflowStepInvalidRounds,
    SEWorkflowStepInvalidTestsFirst,
    SEWorkflowStepInvalidTier,
    SEWorkflowStepInvalidTimeout,
    SEWorkflowStepInvalidTools,
)
from hscaffold.model.engine.orchestrator.pack.step.step import WorkflowStep
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentTier, AgentTool
from hscaffold.model.extension.catalog.enums import ReasoningLevel


class TestWorkflowStep:
    def test_defaults(self) -> None:
        step = WorkflowStep.model_validate({"name": "plan", "kind": "run-agent"})
        assert step.name == "plan"
        assert step.kind is StepKind.RUN_AGENT
        assert step.agent_kind is None
        assert step.tier is None
        assert step.reasoning is None
        assert step.max_turns is None
        assert step.max_agents is None
        assert step.rounds is None
        assert step.timeout_s is None
        assert step.tests_first is False
        assert step.tools == []
        assert step.capabilities == []
        assert WorkflowStep.TURNS_MIN == 1
        assert WorkflowStep.AGENTS_MIN == 1
        assert WorkflowStep.ROUNDS_MIN == 0
        assert WorkflowStep.TIMEOUT_S_MIN == 1
        assert WorkflowStep.AGENT_FIELDS == (
            "agent_kind",
            "tier",
            "reasoning",
            "max_turns",
            "max_agents",
            "tests_first",
            "tools",
            "capabilities",
        )

    def test_full_valid_construction(self) -> None:
        step = WorkflowStep.model_validate(
            {
                "name": "  write-the-tests  ",
                "kind": "run-agent",
                "agent-kind": "test-writer",
                "tier": "mid",
                "reasoning": "high",
                "max-turns": 1,
                "max-agents": 1,
                "rounds": 0,
                "timeout-s": 1,
                "tests-first": True,
                "tools": ["read", "edit"],
                "capabilities": ["headless", "tool-limits"],
            }
        )
        assert step.name == "write-the-tests"
        assert step.kind is StepKind.RUN_AGENT
        assert step.agent_kind is AgentKind.TEST_WRITER
        assert step.tier is AgentTier.MID
        assert step.reasoning is ReasoningLevel.HIGH
        assert step.max_turns == 1
        assert step.max_agents == 1
        assert step.rounds == 0
        assert step.timeout_s == 1
        assert step.tests_first is True
        assert step.tools == [AgentTool.READ, AgentTool.EDIT]
        assert step.capabilities == [AdapterCapability.HEADLESS, AdapterCapability.TOOL_LIMITS]

    def test_none_becomes_the_default(self) -> None:
        step = WorkflowStep.model_validate(
            {
                "name": "plan",
                "kind": "run-agent",
                "agent-kind": None,
                "tier": None,
                "reasoning": None,
                "max-turns": None,
                "max-agents": None,
                "rounds": None,
                "timeout-s": None,
                "tests-first": None,
                "tools": None,
                "capabilities": None,
            }
        )
        assert step == WorkflowStep.model_validate({"name": "plan", "kind": "run-agent"})

    @pytest.mark.parametrize(
        ("key", "value", "error"),
        [
            ("name", None, SEWorkflowStepInvalidName),
            ("name", 3, SEWorkflowStepInvalidName),
            ("name", "", SEWorkflowStepInvalidName),
            ("name", "   ", SEWorkflowStepInvalidName),
            ("name", "Plan", SEWorkflowStepInvalidName),
            ("name", "write_tests", SEWorkflowStepInvalidName),
            ("name", "-plan", SEWorkflowStepInvalidName),
            ("name", "write--tests", SEWorkflowStepInvalidName),
            ("kind", None, SEWorkflowStepInvalidKind),
            ("kind", 1, SEWorkflowStepInvalidKind),
            ("kind", "run_agent", SEWorkflowStepInvalidKind),
            ("agent-kind", "wizard", SEWorkflowStepInvalidAgentKind),
            ("tier", "huge", SEWorkflowStepInvalidTier),
            ("reasoning", "extreme", SEWorkflowStepInvalidReasoning),
            ("max-turns", True, SEWorkflowStepInvalidMaxTurns),
            ("max-turns", 0, SEWorkflowStepInvalidMaxTurns),
            ("max-turns", 1.5, SEWorkflowStepInvalidMaxTurns),
            ("max-turns", "3", SEWorkflowStepInvalidMaxTurns),
            ("max-agents", True, SEWorkflowStepInvalidMaxAgents),
            ("max-agents", 0, SEWorkflowStepInvalidMaxAgents),
            ("max-agents", "3", SEWorkflowStepInvalidMaxAgents),
            ("rounds", False, SEWorkflowStepInvalidRounds),
            ("rounds", -1, SEWorkflowStepInvalidRounds),
            ("rounds", "1", SEWorkflowStepInvalidRounds),
            ("timeout-s", True, SEWorkflowStepInvalidTimeout),
            ("timeout-s", 0, SEWorkflowStepInvalidTimeout),
            ("timeout-s", 1.5, SEWorkflowStepInvalidTimeout),
            ("tests-first", 1, SEWorkflowStepInvalidTestsFirst),
            ("tests-first", "true", SEWorkflowStepInvalidTestsFirst),
            ("tools", "read", SEWorkflowStepInvalidTools),
            ("tools", ["browse"], SEWorkflowStepInvalidTools),
            ("tools", ["read", "read"], SEWorkflowStepInvalidTools),
            ("capabilities", "headless", SEWorkflowStepInvalidCapabilities),
            ("capabilities", ["flying"], SEWorkflowStepInvalidCapabilities),
            ("capabilities", ["hooks", "hooks"], SEWorkflowStepInvalidCapabilities),
        ],
    )
    def test_rejects_bad_values(self, key: str, value: JsonValue, error: Type[SEInvalidModelException]) -> None:
        data: Dict[str, JsonValue] = {"name": "plan", "kind": "run-agent", key: value}
        with pytest.raises(error, match=f"Invalid {key}: "):
            WorkflowStep.model_validate(data)

    @pytest.mark.parametrize("key", ["approve", "skip-review", "colour"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        with pytest.raises(ValidationError, match=key):
            WorkflowStep.model_validate({"name": "plan", "kind": "run-agent", key: True})

    def test_round_trip(self) -> None:
        data: Dict[str, JsonValue] = {
            "name": "review",
            "kind": "run-agent",
            "agent-kind": "reviewer",
            "tier": "strong",
            "reasoning": "medium",
            "max-turns": 40,
            "max-agents": 2,
            "rounds": 3,
            "timeout-s": 600,
            "tests-first": True,
            "tools": ["read", "search"],
            "capabilities": ["structured-output"],
        }
        step = WorkflowStep.model_validate(data)
        dumped = step.model_dump(mode="json")
        assert dumped == data
        assert WorkflowStep.model_validate(dumped) == step

    def test_an_unknown_kind_is_quoted_beside_the_six_known_ones(self) -> None:
        with pytest.raises(SEWorkflowStepInvalidKind) as raised:
            WorkflowStep.model_validate({"name": "ship", "kind": "deploy"})
        message = str(raised.value)
        assert "'deploy'" in message
        assert all(kind.value in message for kind in StepKind)

    @pytest.mark.parametrize(
        "value",
        [
            "screen-drawer",
            "mockup-drawer",
            "spec-writer",
            "spec-reviewer",
            "spec-judge",
            "data-modeller",
            "interviewer",
            "persona-writer",
            "scenario-writer",
            "qa-triager",
            "convention-analyst",
        ],
    )
    def test_a_step_names_a_role_kind_like_any_kind(self, value: str) -> None:
        step = WorkflowStep.model_validate(
            {
                "name": "draft",
                "kind": "run-agent",
                "agent-kind": value,
                "tier": "mid",
                "reasoning": "high",
                "max-turns": 12,
            }
        )
        assert step.agent_kind is AgentKind(value)
        assert step.tier is AgentTier.MID
        assert step.reasoning is ReasoningLevel.HIGH
        assert step.max_turns == 12

    @pytest.mark.parametrize("kind", [kind for kind in StepKind if kind is not StepKind.RUN_AGENT])
    def test_a_step_that_runs_no_agent_needs_only_a_name_and_a_kind(self, kind: StepKind) -> None:
        step = WorkflowStep.model_validate(
            {"name": "gate", "kind": kind.value, "rounds": 2, "timeout-s": 60, "tests-first": False, "tools": []}
        )
        assert step.kind is kind
        assert step.rounds == 2
        assert step.timeout_s == 60

    @pytest.mark.parametrize("kind", [kind for kind in StepKind if kind is not StepKind.RUN_AGENT])
    @pytest.mark.parametrize(
        ("key", "value"),
        [
            ("agent-kind", "implementer"),
            ("tier", "light"),
            ("reasoning", "low"),
            ("max-turns", 5),
            ("max-agents", 5),
            ("tests-first", True),
            ("tools", ["shell"]),
            ("capabilities", ["hooks"]),
        ],
    )
    def test_an_agent_field_on_a_step_that_runs_no_agent_is_misplaced(
        self, kind: StepKind, key: str, value: JsonValue
    ) -> None:
        with pytest.raises(SEWorkflowStepFieldMisplaced) as raised:
            WorkflowStep.model_validate({"name": "gate", "kind": kind.value, key: value})
        message = str(raised.value)
        assert key in message
        assert kind.value in message

    @pytest.mark.parametrize(
        "error",
        [
            SEWorkflowStepFieldMisplaced,
            SEWorkflowStepInvalidAgentKind,
            SEWorkflowStepInvalidCapabilities,
            SEWorkflowStepInvalidKind,
            SEWorkflowStepInvalidMaxAgents,
            SEWorkflowStepInvalidMaxTurns,
            SEWorkflowStepInvalidName,
            SEWorkflowStepInvalidReasoning,
            SEWorkflowStepInvalidRounds,
            SEWorkflowStepInvalidTestsFirst,
            SEWorkflowStepInvalidTier,
            SEWorkflowStepInvalidTimeout,
            SEWorkflowStepInvalidTools,
        ],
    )
    def test_every_exception_is_an_invalid_workflow_step_exception(self, error: Type[SEInvalidModelException]) -> None:
        assert issubclass(error, SEInvalidWorkflowStepException)
        assert issubclass(error, SEInvalidModelException)
