from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue

from tests.harness.workflows.helpers import PLAN, calls_of, simulate, step

PROBLEM = "docs/tickets/T9.99/PLAN.md: task K02: implementer creates src/a.py but pins no interface (LV-P0-03, TKT-3)."
INTERFACE = "erp_demo.a.A: def make(self) -> str."
FIRST: Dict[str, JsonValue] = {
    "summary": "Two tasks.",
    "assumptions": [],
    "tasks": [
        {
            "id": "K01",
            "title": "Tests",
            "agent": "test-writer",
            "depends_on": [],
            "files": ["tests/test_a.py"],
            "brief": "Write the tests.",
            "done_when": "They fail.",
            "interface": "",
        },
        {
            "id": "K02",
            "title": "Code",
            "agent": "implementer",
            "depends_on": ["K01"],
            "files": ["src/a.py"],
            "brief": "Write the code.",
            "done_when": "The tests pass.",
            "interface": "",
        },
    ],
}


def fixed_plan() -> Dict[str, JsonValue]:
    plan = copy.deepcopy(FIRST)
    tasks = plan["tasks"]
    assert isinstance(tasks, list)
    for task in tasks:
        assert isinstance(task, dict)
        task["interface"] = INTERFACE
    return plan


def answers(*plans: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
    return {
        "ticket-writer": {"id": "T9.99", "title": "Demo", "criteria": 1, "specs": ["D438"], "assumptions": []},
        "planner": list(plans),
        "scribe": {"written": ["PLAN.md"], "problems": []},
    }


def commands(*plan_checks: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
    return {
        "tickets.py done": step([], 1),
        "check_ticket.py": step([]),
        "planner_facts.py": step(["facts"]),
        "plan.py write": step([json.dumps({"tasks": 2, "waves": 2, "widest": 1})]),
        "check_plan.py": list(plan_checks),
        "ticket_refs.py check": step([]),
        "plan.py check": step([]),
    }


def check_steps(ran: Dict[str, JsonValue]) -> List[str]:
    prompts = [str(call["prompt"]).split("\n", 1)[0] for call in calls_of(ran, "runner")]
    return [prompt for prompt in prompts if "check_plan.py T9.99" in prompt]


class TestPlanFixRound:
    """L-72: a plan that fails check_plan.py goes back to the planner once, and its card moves only when it passes."""

    def test_a_refused_plan_goes_back_to_the_planner_with_the_problems(self, tmp_path: Path) -> None:
        checks = commands(step([PROBLEM], 1), step([]))
        ran = simulate(tmp_path, PLAN, checks, answers(FIRST, fixed_plan()))
        planners = calls_of(ran, "planner")
        assert [call["label"] for call in planners] == ["planner T9.99", "planner fix T9.99"]
        assert PROBLEM in str(planners[1]["prompt"])
        assert "Your graph was:" in str(planners[1]["prompt"])
        assert ran["result"]["planCheck"] == "passed"
        assert "stopped" not in ran["result"]

    def test_the_fixed_plan_is_written_and_checked_again(self, tmp_path: Path) -> None:
        checks = commands(step([PROBLEM], 1), step([]))
        ran = simulate(tmp_path, PLAN, checks, answers(FIRST, fixed_plan()))
        writes = [call for call in calls_of(ran, "runner") if "plan.py write --ticket T9.99" in str(call["prompt"])]
        assert [call["label"] for call in writes] == ["plan.py write T9.99", "plan.py write fix T9.99"]
        assert calls_of(ran, "scribe") == []
        assert len(check_steps(ran)) == 2

    def test_the_card_moves_only_when_the_plan_check_passes(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, PLAN, commands(step([])), answers(FIRST))
        steps = check_steps(ran)
        assert len(steps) == 1
        guard = steps[0].split('echo "HS_STEP=board"', 1)[0]
        assert guard.endswith('if [ "$HS_E_plan" = 0 ]; then ')
        assert steps[0].index("HS_STEP=plan") < steps[0].index("HS_STEP=board")

    def test_a_plan_that_still_fails_stops_the_run_and_says_so(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, PLAN, commands(step([PROBLEM], 1)), answers(FIRST, FIRST))
        assert len(calls_of(ran, "planner")) == 2
        assert ran["result"]["stopped"] == "PLAN.md fails check_plan.py"
        assert ran["result"]["planCheck"] == [PROBLEM]
        assert "card stays where it was" in str(ran["result"]["next"])

    def test_a_plan_that_passes_needs_no_fix(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, PLAN, commands(step([])), answers(FIRST))
        assert [call["label"] for call in calls_of(ran, "planner")] == ["planner T9.99"]
        assert len(check_steps(ran)) == 1
