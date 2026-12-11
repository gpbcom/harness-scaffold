"""A blocker reaches the owner of its file, and a task blocked only by its own files is done (REQ-T06-10, D47)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue

from tests.harness.workflows.helpers import DONE, RUN, TASKS, calls_of, gate_commands, simulate, step

FAILED: Dict[str, JsonValue] = {
    "passed": False,
    "failures": [{"check": "pytest", "file": "src/a.py", "detail": "test_a fails"}],
}
PASSED: Dict[str, JsonValue] = {"passed": True, "failures": []}
PROBLEM = "The code needs a change in a file the task does not own."


def blocked(*files: str) -> Dict[str, JsonValue]:
    return {**DONE, "status": "blocked", "blocked_by": [{"file": f, "problem": PROBLEM} for f in files]}


def labels(ran: Dict[str, JsonValue]) -> List[str]:
    calls = ran["calls"]
    assert isinstance(calls, list)
    return [str(c["label"]) for c in calls if isinstance(c, dict) and c.get("agentType") != "runner"]


class TestBlockerOwners:
    def test_a_fixer_blocked_only_by_its_own_file_counts_as_done_and_is_integrated(self, tmp_path: Path) -> None:
        answers = {"implementer": [DONE, blocked("src/a.py"), DONE], "verifier": [FAILED, PASSED]}
        ran = simulate(tmp_path, RUN, gate_commands(), answers)
        ordered = labels(ran)
        assert ordered.count("K02 implementer (fix)") == 1
        assert "verifier round 2" in ordered
        calls = ran["calls"]
        assert isinstance(calls, list)
        fix = next(i for i, c in enumerate(calls) if c.get("label") == "K02 implementer (fix)")
        integrated = [
            i
            for i, c in enumerate(calls)
            if c.get("agentType") == "runner"
            and "ticket_tree.py integrate" in str(c["prompt"])
            and '--task "K02"' in str(c["prompt"])
        ]
        assert any(i > fix for i in integrated)
        assert [line for line in ran["logs"] if "blocked only by its own files" in line]

    def test_a_root_file_blocker_reaches_the_task_that_lists_it(self, tmp_path: Path) -> None:
        first = {**TASKS[0], "files": ["tests/a.py", "pyproject.toml"]}
        outline = step([json.dumps([first, TASKS[1]])])
        answers = {"implementer": [DONE, blocked("pyproject.toml"), DONE], "verifier": [FAILED, PASSED]}
        ran = simulate(tmp_path, RUN, gate_commands(**{"plan.py outline": outline}), answers)
        ordered = labels(ran)
        fix = ordered.index("K02 implementer (fix)")
        owner = ordered.index("K01 test-writer (fix)")
        retry = ordered.index("K02 implementer (fix)", fix + 1)
        assert fix < owner < retry
        assert "stopped" not in ran["result"]

    def test_a_wave_one_blocker_on_a_later_owner_is_kept_for_its_worker_prompt(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(), {"test-writer": blocked("src/a.py")})
        assert "stopped" not in ran["result"]
        assert [c["label"] for c in calls_of(ran, "test-writer")] == ["K01 test-writer"]
        worker = [c for c in calls_of(ran, "implementer") if c["label"] == "K02 implementer"]
        assert len(worker) == 1
        assert PROBLEM in str(worker[0]["prompt"])

    def test_a_run_with_no_blocker_makes_the_same_agent_calls_as_before(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(), {})
        ordered = labels(ran)
        assert ordered[:2] == ["K01 test-writer", "K02 implementer"]
        assert not [label for label in ordered if "(fix)" in label]
        assert "verifier round 1" in ordered
        assert "stopped" not in ran["result"]
