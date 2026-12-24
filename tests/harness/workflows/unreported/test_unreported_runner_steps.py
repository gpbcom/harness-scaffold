from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

import pytest
from pydantic import JsonValue

from tests.harness.workflows.helpers import PLAN, RUN, calls_of, gate_commands, simulate, step

GATE_STEPS = ("status", "outline", "integrated", "review", "plan", "start")
RUN_GATE = ("claim", "status", "integrated", "review", "plan", "start", "paths", "prepare", "board", "settings")
EARLY = "answered before its command had finished"
TRUNCATED: Dict[str, JsonValue] = {
    "exit_code": 0,
    "output": [line for name in GATE_STEPS for line in (f"HS_STEP={name}", f"HS_EXIT_CODE={name}:0")],
}
UNFINISHED: Dict[str, JsonValue] = {
    "exit_code": 0,
    "output": [line for name in RUN_GATE for line in (f"HS_STEP={name}", f"HS_EXIT_CODE={name}:0")],
}
SILENT: List[JsonValue] = [
    {"exit_code": 0, "output": []},
    {"exit_code": 0, "output": ["**Plan:** 🟢 Approved"]},
    None,
    TRUNCATED,
    UNFINISHED,
    {"throws": "agent({schema}): subagent completed without calling StructuredOutput"},
]
REASONS: List[str] = [
    EARLY,
    EARLY,
    "ended without its result",
    "cut its output short before its closing HS_DONE line",
    "cut its output short before its closing HS_DONE line",
    "ended without its result",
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
    """TKT-7: a runner step that reports nothing is retried, at most three attempts, and never read as a verdict.

    A T1.39 run got ``{"exit_code": 0, "output": []}`` from its gate's runner and stopped on "Plan not approved (no
    status line)", although the plan was approved and a relaunch passed the same gate.
    """

    def gate_calls(self, ran: Dict[str, JsonValue]) -> List[Dict[str, JsonValue]]:
        return [call for call in calls_of(ran, "runner") if call["label"] == "gate T9.99"]

    @pytest.mark.parametrize("silent", SILENT)
    def test_a_gate_runner_that_reports_nothing_is_retried_and_the_run_goes_on(
        self, tmp_path: Path, silent: JsonValue
    ) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(), {}, replies=[silent])
        gate = self.gate_calls(ran)
        assert len(gate) == 2
        assert str(gate[1]["prompt"]).startswith(str(gate[0]["prompt"]))
        assert "its answer was refused" in str(gate[1]["prompt"])
        assert "stopped" not in ran["result"], ran["result"]
        assert ran["result"]["awaitingReview"] is True

    @pytest.mark.parametrize(("silent", "reason"), list(zip(SILENT, REASONS, strict=True)))
    def test_a_gate_runner_refused_at_every_attempt_stops_with_what_it_did(
        self, tmp_path: Path, silent: JsonValue, reason: str
    ) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(), {}, replies=[silent] * 4)
        assert len(self.gate_calls(ran)) == 3
        assert len(ran["calls"]) == 3
        stopped = str(ran["result"]["stopped"])
        assert "Plan not approved" not in stopped
        assert stopped == (
            f"The gate's runner {reason}, 3 times: its answers were refused and nothing was started. "
            "Run /ticket-run T9.99 again."
        )

    def test_a_runner_that_answers_before_its_command_has_finished_is_told_so_and_retried(self, tmp_path: Path) -> None:
        """L-112: the T5.28 gate's runner called Bash and StructuredOutput in one turn, twice, and the run stopped.

        Its answer, ``{"exit_code": 0, "output": []}``, came before the command's result. Every attempt after it is
        told why the answer before it was refused, and a third attempt is made before the run stops.
        """
        early: JsonValue = {"exit_code": 0, "output": []}
        ran = simulate(tmp_path, RUN, gate_commands(), {}, replies=[early, early])
        gate = self.gate_calls(ran)
        assert len(gate) == 3
        for retry in gate[1:]:
            assert f"The runner before you {EARLY}, and its answer was refused." in str(retry["prompt"])
        assert "stopped" not in ran["result"], ran["result"]
        assert ran["result"]["awaitingReview"] is True
        refused = [line for line in ran["logs"] if f"gate T9.99 {EARLY}: its answer is refused" in str(line)]
        assert len(refused) == 2

    def test_an_answer_with_every_mark_but_without_the_closing_line_is_never_read_as_a_verdict(
        self, tmp_path: Path
    ) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(), {}, replies=[UNFINISHED] * 3)
        assert calls_of(ran, "integrator") == []
        assert "cut its output short before its closing HS_DONE line, 3 times" in str(ran["result"]["stopped"])

    def test_a_plan_not_approved_is_still_read_from_a_status_step_that_ran(self, tmp_path: Path) -> None:
        status = step(["**Plan:** 🟡 Awaiting approval"], 1)
        ran = simulate(tmp_path, RUN, gate_commands(**{"grep -m1": status}), {})
        assert len(self.gate_calls(ran)) == 1
        assert "Plan not approved (**Plan:** 🟡 Awaiting approval)" in str(ran["result"]["stopped"])

    def test_an_integration_whose_runner_ends_without_a_result_is_run_again_and_the_run_goes_on(
        self, tmp_path: Path
    ) -> None:
        integrating = ["shell"] * 2 + [{"throws": "subagent completed without calling StructuredOutput"}]
        ran = simulate(tmp_path, RUN, gate_commands(), {}, replies=list(integrating))
        runners = [call["label"] for call in calls_of(ran, "runner")]
        assert runners[:2] == ["gate T9.99", "outline 1/1 T9.99"]
        assert runners[2] == runners[3]
        assert str(runners[2]).startswith("integrate ")
        assert "error" not in ran
        assert calls_of(ran, "integrator") == []
        assert ran["result"]["awaitingReview"] is True

    @pytest.mark.parametrize("workflow", [RUN, PLAN])
    def test_every_runner_prompt_gives_its_time_limit_and_waits_for_the_result(
        self, tmp_path: Path, workflow: str
    ) -> None:
        commands = gate_commands() if workflow == RUN else {"tickets.py done": step([], 1)}
        ran = simulate(tmp_path, workflow, commands, {} if workflow == RUN else PLAN_ANSWERS)
        prompts = [str(call["prompt"]) for call in calls_of(ran, "runner")]
        assert prompts
        for prompt in prompts:
            assert "Give that Bash call timeout: 1800000, never run_in_background" in prompt
            assert "Call StructuredOutput only in a later turn, once the Bash result has come back" in prompt
            assert 'echo "HS_DONE"' in prompt.split("\n")[0]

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
