from __future__ import annotations

# Standard library imports
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.engine.orchestrator.pack.exception import SEWorkflowPackRemovesControl
from hscaffold.model.engine.orchestrator.pack.pack import WorkflowPack
from tests.model.engine.orchestrator.pack.pack.helpers import (
    default_pack,
    default_steps,
    smallest_pack,
    smallest_steps,
)


class TestWorkflowPackControl:
    def _position(self, steps: List[Dict[str, JsonValue]], name: str) -> int:
        return [step["name"] for step in steps].index(name)

    def _packed(self, steps: List[Dict[str, JsonValue]]) -> Dict[str, JsonValue]:
        return {**default_pack(), "steps": [*steps]}

    def _without(self, name: str) -> Dict[str, JsonValue]:
        steps = default_steps()
        del steps[self._position(steps, name)]
        return self._packed(steps)

    def _moved(self, name: str, after: str) -> Dict[str, JsonValue]:
        steps = default_steps()
        step = steps.pop(self._position(steps, name))
        steps.insert(self._position(steps, after) + 1, step)
        return self._packed(steps)

    def _added(self, step: Dict[str, JsonValue], after: str) -> Dict[str, JsonValue]:
        steps = default_steps()
        steps.insert(self._position(steps, after) + 1, step)
        return self._packed(steps)

    @pytest.mark.parametrize(
        ("dropped", "control"),
        [
            ("plan-approval", "the plan's approval"),
            ("start-gate", "the start rule"),
            ("done-check", "the project's checks"),
            ("code-review", "the person's code review"),
            ("finish", "one commit per ticket"),
        ],
    )
    def test_a_pack_that_drops_a_control_is_refused(self, dropped: str, control: str) -> None:
        with pytest.raises(SEWorkflowPackRemovesControl) as raised:
            WorkflowPack.model_validate(self._without(dropped))

        assert control in str(raised.value)

    @pytest.mark.parametrize(
        ("moved", "after", "control"),
        [
            ("plan-approval", "waves", "the plan's approval"),
            ("start-gate", "waves", "the start rule"),
            ("done-check", "start-gate", "the project's checks"),
            ("code-review", "review", "the person's code review"),
            ("finish", "explain", "one commit per ticket"),
        ],
    )
    def test_a_pack_that_moves_a_control_out_of_place_is_refused(self, moved: str, after: str, control: str) -> None:
        with pytest.raises(SEWorkflowPackRemovesControl) as raised:
            WorkflowPack.model_validate(self._moved(moved, after))

        assert control in str(raised.value)

    @pytest.mark.parametrize("after", ["plan", "done-check", "code-review", "finish"])
    def test_a_pack_with_a_second_commit_is_refused(self, after: str) -> None:
        data = self._added({"name": "early-finish", "kind": "commit-and-publish"}, after)

        with pytest.raises(SEWorkflowPackRemovesControl) as raised:
            WorkflowPack.model_validate(data)

        assert "one commit per ticket" in str(raised.value)

    def test_the_smallest_pack_without_its_gate_is_refused(self) -> None:
        data = {**smallest_pack(), "steps": [*smallest_steps()[1:]]}

        with pytest.raises(SEWorkflowPackRemovesControl) as raised:
            WorkflowPack.model_validate(data)

        assert "the project's checks" in str(raised.value)

    @pytest.mark.parametrize(
        ("key", "value"),
        [
            ("approve", {"person": False}),
            ("start-rule", False),
            ("credit-check", False),
            ("max-cpu-percent", 100),
            ("assignee", False),
            ("checks", []),
        ],
    )
    @pytest.mark.parametrize("level", ["pack", "step"])
    def test_a_key_that_would_turn_a_control_off_does_not_exist(self, level: str, key: str, value: JsonValue) -> None:
        steps = default_steps()
        extra: Dict[str, JsonValue] = {}
        target = extra if level == "pack" else steps[self._position(steps, "plan-approval")]
        target[key] = value
        data = {**self._packed(steps), **extra}

        with pytest.raises(ValidationError):
            WorkflowPack.model_validate(data)

    @pytest.mark.parametrize(
        ("step", "after"),
        [
            ({"name": "security-gate", "kind": "run-gate"}, "plan"),
            ({"name": "security-gate", "kind": "run-gate"}, "done-check"),
            ({"name": "security-gate", "kind": "run-gate"}, "explain"),
            ({"name": "security-review", "kind": "run-agent", "agent-kind": "reviewer"}, "integrate"),
            ({"name": "security-review", "kind": "run-agent", "agent-kind": "reviewer"}, "review"),
        ],
    )
    def test_a_pack_that_only_adds_a_check_is_accepted(self, step: Dict[str, JsonValue], after: str) -> None:
        pack = WorkflowPack.model_validate(self._added(step, after))

        assert step["name"] in [kept.name for kept in pack.steps]
        assert len(pack.steps) == len(default_steps()) + 1

    @pytest.mark.parametrize("tool", ["edit", "write", "shell"])
    @pytest.mark.parametrize(
        ("agent", "after", "control"),
        [("planner", "plan", "the plan's approval"), ("reviewer", "review", "the project's checks")],
    )
    def test_a_read_only_agent_with_a_write_tool_is_refused(
        self, agent: str, after: str, control: str, tool: str
    ) -> None:
        step: Dict[str, JsonValue] = {"name": "writer", "kind": "run-agent", "agent-kind": agent, "tools": [tool]}

        with pytest.raises(SEWorkflowPackRemovesControl) as raised:
            WorkflowPack.model_validate(self._added(step, after))

        assert control in str(raised.value)

    def test_a_planner_that_builds_without_an_approval_or_a_start_rule_is_refused(self) -> None:
        planner: Dict[str, JsonValue] = {
            "name": "build",
            "kind": "run-agent",
            "agent-kind": "planner",
            "tools": ["edit", "write", "shell"],
        }
        data = {**smallest_pack(), "steps": [smallest_steps()[0], planner, *smallest_steps()[1:]]}

        with pytest.raises(SEWorkflowPackRemovesControl):
            WorkflowPack.model_validate(data)

    def test_an_approval_that_comes_before_the_plan_is_refused(self) -> None:
        with pytest.raises(SEWorkflowPackRemovesControl) as raised:
            WorkflowPack.model_validate(self._moved("plan", "start-gate"))

        assert "the plan's approval" in str(raised.value)

    @pytest.mark.parametrize(
        ("after", "control"),
        [("plan", "the plan's approval"), ("done-check", "the project's checks")],
    )
    def test_a_fixed_command_outside_the_controls_is_refused(self, after: str, control: str) -> None:
        with pytest.raises(SEWorkflowPackRemovesControl) as raised:
            WorkflowPack.model_validate(self._added({"name": "command", "kind": "run-command"}, after))

        assert control in str(raised.value)

    def test_an_explainer_that_can_write_after_the_last_gate_is_refused(self) -> None:
        step: Dict[str, JsonValue] = {
            "name": "writer",
            "kind": "run-agent",
            "agent-kind": "explainer",
            "tools": ["write"],
        }

        with pytest.raises(SEWorkflowPackRemovesControl) as raised:
            WorkflowPack.model_validate(self._added(step, "explain"))

        assert "the project's checks" in str(raised.value)

    @pytest.mark.parametrize(
        ("step", "after"),
        [
            ({"name": "command", "kind": "run-command"}, "integrate"),
            ({"name": "scout", "kind": "run-agent", "agent-kind": "planner", "tools": ["read", "search"]}, "plan"),
            ({"name": "notes", "kind": "run-agent", "agent-kind": "explainer", "tools": ["write"]}, "integrate"),
        ],
    )
    def test_a_step_that_stays_within_the_controls_is_accepted(self, step: Dict[str, JsonValue], after: str) -> None:
        pack = WorkflowPack.model_validate(self._added(step, after))

        assert step["name"] in [kept.name for kept in pack.steps]
