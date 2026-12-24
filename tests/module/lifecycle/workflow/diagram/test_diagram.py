from __future__ import annotations

from typing import Dict

import pytest
from pydantic import JsonValue

from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.model.engine.orchestrator.pack.step.step import WorkflowStep
from hscaffold.module.lifecycle.workflow.diagram.diagram import WorkflowDiagram

LABELS = [
    "plan (run-agent, planner, strong, high, 40 turns)",
    "plan-approval (stop-for-person)",
    "start-gate (run-gate)",
    "waves (run-agent)",
    "integrate (integrate-handoffs)",
    "done-check (run-gate)",
    "review (run-agent, reviewer, strong)",
    "explain (run-agent, explainer, mid)",
    "code-review (stop-for-person)",
    "finish (commit-and-publish)",
]


def drawn() -> str:
    return WorkflowDiagram().draw(WorkflowPackFile().read("default"))


class TestWorkflowDiagram:
    def test_the_header(self) -> None:
        assert WorkflowDiagram.HEADER == "flowchart TD"
        assert drawn().startswith("flowchart TD\n")

    def test_the_text_has_lf_line_ends_and_a_final_one(self) -> None:
        text = drawn()
        assert text.endswith("\n")
        assert not text.endswith("\n\n")
        assert "\r" not in text

    def test_there_is_one_node_per_step_in_order_with_its_label(self) -> None:
        nodes = [line for line in drawn().splitlines() if '["' in line]
        assert nodes == [f'    s{index}["{label}"]' for index, label in enumerate(LABELS, start=1)]

    def test_each_step_is_linked_to_the_next_one(self) -> None:
        pack = WorkflowPackFile().read("default")
        edges = [line for line in WorkflowDiagram().draw(pack).splitlines() if "-->" in line]
        assert len(edges) == len(pack.steps) - 1
        assert edges == [f"    s{index} --> s{index + 1}" for index in range(1, len(pack.steps))]

    def test_the_text_holds_the_header_the_nodes_and_the_edges_only(self) -> None:
        assert len(drawn().splitlines()) == 1 + len(LABELS) + len(LABELS) - 1

    @pytest.mark.parametrize(
        ("data", "label"),
        [
            ({"name": "gate", "kind": "run-gate", "rounds": 2}, "gate (run-gate)"),
            (
                {"name": "waves", "kind": "run-agent", "max-agents": 8, "tests-first": True},
                "waves (run-agent)",
            ),
            ({"name": "explain", "kind": "run-agent", "agent-kind": "explainer"}, "explain (run-agent, explainer)"),
            ({"name": "work", "kind": "run-agent", "tier": "mid", "max-turns": 5}, "work (run-agent, mid, 5 turns)"),
            ({"name": "work", "kind": "run-agent", "reasoning": "low"}, "work (run-agent, low)"),
        ],
    )
    def test_a_label_leaves_out_the_fields_a_step_does_not_set(self, data: Dict[str, JsonValue], label: str) -> None:
        assert WorkflowDiagram().label(WorkflowStep.model_validate(data)) == label
