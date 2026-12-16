from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

import pytest
from pydantic import JsonValue

from tests.harness.workflows.helpers import PLAN, RUN, calls_of, gate_commands, simulate, step

GATE_STEPS = ("status", "outline", "integrated", "review", "plan", "start")
TRUNCATED: Dict[str, JsonValue] = {
    "exit_code": 0,
    "output": [line for name in GATE_STEPS for line in (f"HS_STEP={name}", f"HS_EXIT_CODE={name}:0")],
}
SILENT: List[JsonValue] = [
    {"exit_code": 0, "output": []},
    {"exit_code": 0, "output": ["**Plan:** 🟢 Approved"]},
    None,
    TRUNCATED,
    {"throws": "agent({schema}): subagent completed without calling StructuredOutput"},
]
PLAN_ANSWERS: Dict[str, JsonValue] = {
    "ticket-writer": {"id": "T9.99", "title": "Demo", "criteria": 1, "specs": ["D438"], "assumptions": []},
    "planner": {
        "summary": "One task.",
        "assumptions": [],
        "tasks": [
            {
                "id": "K01",
                "title": "Tests",
                "agent": "test-writer",
                "depends_on": [],
                "files": ["tests/a.py"],
                "brief": "Write the tests.",
                "done_when": "They fail.",
                "interface": "",
            }
        ],
    },
    "scribe": {"written": ["PLAN.md"], "problems": []},
}


class TestUnreportedRunnerSteps:
    """TKT-7: a runner step that reports nothing is retried once, the same command line, and never read as a verdict.

    A T1.39 run got ``{"exit_code": 0, "output": []}`` from its gate's runner and stopped on "Plan not approved (no
    status line)", although the plan was approved and a relaunch passed the same gate.
    """

    def gate_calls(self, ran: Dict[str, JsonValue]) -> List[Dict[str, JsonValue]]:
        return [call for call in calls_of(ran, "runner") if call["label"] == "gate T9.99"]

    @pytest.mark.parametrize("silent", SILENT)
    def test_a_gate_runner_that_reports_nothing_is_retried_once_and_the_run_goes_on(
        self, tmp_path: Path, silent: JsonValue
    ) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(), {}, replies=[silent])
        gate = self.gate_calls(ran)
        assert len(gate) == 2
        assert gate[0]["prompt"] == gate[1]["prompt"]
        assert "stopped" not in ran["result"], ran["result"]
        assert ran["result"]["awaitingReview"] is True

    @pytest.mark.parametrize("silent", SILENT)
    def test_a_gate_runner_that_reports_nothing_twice_stops_honestly(self, tmp_path: Path, silent: JsonValue) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(), {}, replies=[silent, silent])
        assert len(self.gate_calls(ran)) == 2
        assert len(ran["calls"]) == 2
        stopped = str(ran["result"]["stopped"])
        assert "Plan not approved" not in stopped
        assert (
            stopped == "The gate's runner returned no output twice: nothing was started. Run /ticket-run T9.99 again."
        )

    def test_a_plan_not_approved_is_still_read_from_a_status_step_that_ran(self, tmp_path: Path) -> None:
        status = step(["**Plan:** 🟡 Awaiting approval"], 1)
        ran = simulate(tmp_path, RUN, gate_commands(**{"grep -m1": status}), {})
        assert len(self.gate_calls(ran)) == 1
        assert "Plan not approved (**Plan:** 🟡 Awaiting approval)" in str(ran["result"]["stopped"])

    def test_an_integration_whose_runner_ends_without_a_result_is_run_again_and_the_run_goes_on(
        self, tmp_path: Path
    ) -> None:
        integrating = ["shell"] * 4 + [{"throws": "subagent completed without calling StructuredOutput"}]
        ran = simulate(tmp_path, RUN, gate_commands(), {}, replies=list(integrating))
        runners = [call["label"] for call in calls_of(ran, "runner")]
        assert runners[4] == runners[5]
        assert str(runners[4]).startswith("integrate ")
        assert "error" not in ran
        assert calls_of(ran, "integrator") == []
        assert ran["result"]["awaitingReview"] is True

    @pytest.mark.parametrize("workflow", [RUN, PLAN])
    def test_every_runner_prompt_gives_its_bash_call_a_time_limit(self, tmp_path: Path, workflow: str) -> None:
        commands = gate_commands() if workflow == RUN else {"tickets.py done": step([], 1)}
        ran = simulate(tmp_path, workflow, commands, {} if workflow == RUN else PLAN_ANSWERS)
        prompts = [str(call["prompt"]) for call in calls_of(ran, "runner")]
        assert prompts
        for prompt in prompts:
            assert "Give that Bash call timeout: 1800000, never run_in_background" in prompt

    def test_every_runner_step_of_the_plan_workflow_is_retried_too(self, tmp_path: Path) -> None:
        commands = {
            "tickets.py done": step([], 1),
            "plan.py write": step([json.dumps({"tasks": 1, "waves": 1, "widest": 1})]),
        }
        ran = simulate(tmp_path, PLAN, commands, PLAN_ANSWERS, replies=[{"exit_code": 0, "output": []}])
        done = [call for call in calls_of(ran, "runner") if call["label"] == "done check T9.99"]
        assert len(done) == 2
        assert "stopped" not in ran["result"], ran["result"]
        assert ran["result"]["tasks"] == 1
