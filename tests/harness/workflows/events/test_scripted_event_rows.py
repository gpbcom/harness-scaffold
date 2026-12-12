"""The workflows write their event rows with ``progress.py event`` in a runner step, not through the scribe.

In P0 the scribe, a haiku agent, spent 136 steps and 29.38M tokens, most of them appending rows to the 📝 Events
table (LV-P0-09). The scribe keeps what needs writing: TICKET.md's status, PLAN.md's Push line, REVIEW.md, the review
state and the follow-ups (TKT-10). A checkout whose ``progress.py`` has no ``event`` command yet still gets its rows,
from the scribe (TKT-11).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue

from tests.harness.workflows.helpers import DONE, PLAN, RUN, calls_of, gate_commands, simulate, step

APPEND = "Append to the Events table"
PLANNED: Dict[str, JsonValue] = {
    "summary": "Two tasks.",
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
PLAN_ANSWERS: Dict[str, JsonValue] = {
    "ticket-writer": {"id": "T9.99", "title": "Demo", "criteria": 1, "specs": ["D438"], "assumptions": []},
    "planner": PLANNED,
    "scribe": {"written": ["PLAN.md"], "problems": []},
}


class TestScriptedEventRows:
    def event_steps(self, ran: Dict[str, JsonValue]) -> List[str]:
        prompts = [str(call["prompt"]).split("\n", 1)[0] for call in calls_of(ran, "runner")]
        return [prompt for prompt in prompts if " event --ticket T9.99 " in prompt]

    def plan_commands(self, plan_exit: int = 0) -> Dict[str, Dict[str, JsonValue]]:
        return {
            "tickets.py done": step([], 1),
            "check_ticket.py": step([]),
            "planner_facts.py": step(["facts"]),
            "plan.py write": step([json.dumps({"tasks": 2, "waves": 2, "widest": 1})]),
            "check_plan.py": step([] if plan_exit == 0 else ["PLAN.md: a problem."], plan_exit),
            "ticket_refs.py check": step([]),
            "plan.py check": step([]),
        }

    def test_a_run_writes_its_rows_with_progress_py_and_the_scribe_appends_none(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(), {})
        steps = self.event_steps(ran)
        assert len(steps) == 1
        assert "--row '| Wave 1: 1 of 1 tasks done | workers | ✅ |'" in steps[0]
        assert "Waiting for the person'\\''s code review" in steps[0]
        scribes = [str(call["prompt"]) for call in calls_of(ran, "scribe")]
        assert len(scribes) == 1
        assert APPEND not in scribes[0]
        assert "REVIEW.md" in scribes[0]
        assert "**Push:** 🟡 Awaiting code review" in scribes[0]

    def test_a_stop_in_a_wave_writes_its_rows_and_the_timings_in_one_runner_step(self, tmp_path: Path) -> None:
        failed = {**DONE, "status": "failed", "note": "it did not build"}
        ran = simulate(tmp_path, RUN, gate_commands(), {"implementer": failed})
        assert str(ran["result"]["stopped"]).startswith("Wave 2: K02 not done")
        steps = self.event_steps(ran)
        assert len(steps) == 1
        assert "--row '| Stopped in wave 2: K02 not done | workflow | ❌ |'" in steps[0]
        assert "timings --ticket T9.99 --write" in steps[0]
        assert calls_of(ran, "scribe") == []

    def test_a_stop_in_verify_needs_no_scribe(self, tmp_path: Path) -> None:
        failure = {"check": "mypy", "file": "src/a.py", "detail": "module 'x' has no `y` ($z)", "environment": True}
        ran = simulate(tmp_path, RUN, gate_commands(), {"verifier": {"passed": False, "failures": [failure]}})
        steps = self.event_steps(ran)
        assert len(steps) == 1
        assert "Stopped: environment problem" in steps[0]
        assert "module '\\''x'\\'' has no `y` ($z)" in steps[0]
        assert "timings --ticket T9.99 --write" in steps[0]
        assert calls_of(ran, "scribe") == []

    def test_a_checkout_without_the_event_command_gets_its_rows_from_the_scribe(self, tmp_path: Path) -> None:
        commands = gate_commands(**{"progress.py": step(["usage: progress.py watch"], 2)})
        ran = simulate(tmp_path, RUN, commands, {})
        fallback = [str(c["prompt"]) for c in calls_of(ran, "scribe") if c["label"] == "scribe events T9.99"]
        assert len(fallback) == 1
        assert APPEND in fallback[0]
        assert "| Wave 1: 1 of 1 tasks done | workers | ✅ |" in fallback[0]

    def test_the_plan_row_is_written_by_progress_py(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, PLAN, self.plan_commands(), PLAN_ANSWERS)
        steps = self.event_steps(ran)
        assert len(steps) == 1
        assert "--row '| Plan written: 2 tasks, 2 waves | ticket-plan | ⏳ Awaiting approval |'" in steps[0]
        for command in ("ticket_refs.py sync", "timings --ticket T9.99 --write", "board.py move", "check_plan.py"):
            assert command in steps[0], command
        assert not [c for c in calls_of(ran, "scribe") if APPEND in str(c["prompt"])]

    def test_a_failing_plan_check_is_recorded_by_progress_py(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, PLAN, self.plan_commands(plan_exit=1), PLAN_ANSWERS)
        steps = self.event_steps(ran)
        assert len(steps) == 3
        assert "--row '| Plan fixed: 2 tasks, 2 waves | ticket-plan | ⏳ Awaiting approval |'" in steps[1]
        assert "--row '| Plan check failed: 1 problems | ticket-plan | ⚠️ |'" in steps[2]
        assert not [c for c in calls_of(ran, "scribe") if APPEND in str(c["prompt"])]

    def test_a_plan_whose_checkout_has_no_event_command_gets_its_row_from_the_scribe(self, tmp_path: Path) -> None:
        commands = {**self.plan_commands(), "progress.py event": step(["usage: progress.py watch"], 2)}
        ran = simulate(tmp_path, PLAN, commands, PLAN_ANSWERS)
        fallback = [str(c["prompt"]) for c in calls_of(ran, "scribe") if c["label"] == "scribe events T9.99"]
        assert len(fallback) == 1
        assert "| Plan written: 2 tasks, 2 waves | ticket-plan | ⏳ Awaiting approval |" in fallback[0]
