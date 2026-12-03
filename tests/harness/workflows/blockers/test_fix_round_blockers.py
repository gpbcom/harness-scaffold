"""A fixer of a verify round blocked by another task's file sends it to its owner in the same round (TKT-19, gap 18).

In T1.19 the fixer of K05 was blocked three rounds in a row by K01's stale test: the round only integrated what the
fixers did, so the next verifier ran on an unchanged tree until the run stopped after ``MAX_FIX_ROUNDS``.

A fixer blocked by a file no task of the plan owns stops the run for a plan change, as a wave's task does (L-44): in
T1.45 (2026-12-03) the fixer of K02 was blocked by four ``erp_ci`` folders no task owned, and the Verify phase ran a
second 22-minute verifier round that could only fail the same way.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue

from tests.harness.workflows.helpers import DONE, RUN, calls_of, gate_commands, simulate

FAILED: Dict[str, JsonValue] = {
    "passed": False,
    "failures": [{"check": "pytest", "file": "src/a.py", "detail": "test_a fails"}],
}
PASSED: Dict[str, JsonValue] = {"passed": True, "failures": []}
PROBLEM = "The test imports a helper that was renamed."


def blocked(*files: str) -> Dict[str, JsonValue]:
    return {**DONE, "status": "blocked", "blocked_by": [{"file": f, "problem": PROBLEM} for f in files]}


def labels(ran: Dict[str, JsonValue]) -> List[str]:
    calls = ran["calls"]
    assert isinstance(calls, list)
    return [str(c["label"]) for c in calls if isinstance(c, dict) and c.get("agentType") != "runner"]


class TestFixRoundBlockers:
    def test_the_owner_of_a_blocking_file_fixes_it_in_the_same_round_then_the_fixer_is_retried(
        self, tmp_path: Path
    ) -> None:
        answers = {"implementer": [DONE, blocked("tests/a.py"), DONE], "verifier": [FAILED, PASSED]}
        ran = simulate(tmp_path, RUN, gate_commands(), answers)
        ordered = labels(ran)
        fix = ordered.index("K02 implementer (fix)")
        owner = ordered.index("K01 test-writer (fix)")
        retry = ordered.index("K02 implementer (fix)", fix + 1)
        second = ordered.index("verifier round 2")
        assert fix < owner < retry < second
        assert [line for line in ran["logs"] if "their owners fix them before the retry (TKT-19)" in line]

    def test_a_blocking_file_no_task_owns_gets_no_extra_fix_agent(self, tmp_path: Path) -> None:
        answers = {"implementer": [DONE, blocked(".github/workflows/agent.yml"), DONE], "verifier": [FAILED, PASSED]}
        ran = simulate(tmp_path, RUN, gate_commands(), answers)
        assert [c["label"] for c in calls_of(ran, "test-writer")] == ["K01 test-writer"]
        assert [c["label"] for c in calls_of(ran, "implementer")].count("K02 implementer (fix)") == 1
        assert not [line for line in ran["logs"] if "fix them before the retry" in line]

    def test_a_fixer_blocked_by_a_file_no_task_owns_stops_the_run_for_a_plan_change(self, tmp_path: Path) -> None:
        unowned = ".github/scripts/erp_ci/bugs/record.py"
        answers = {"implementer": [DONE, blocked(unowned)], "verifier": [FAILED, FAILED, FAILED]}
        ran = simulate(tmp_path, RUN, gate_commands(), answers)
        assert [c["label"] for c in calls_of(ran, "verifier")] == ["verifier round 1"]
        assert calls_of(ran, "reviewer") == []
        assert ran["result"]["blockedBy"] == [{"task": "K02", "file": unowned, "problem": PROBLEM}]
        stopped = str(ran["result"]["stopped"])
        assert stopped.startswith("Verify: blocked by file(s) no task of the approved plan owns, not retried (TKT-19)")
        assert f"No task of the approved plan owns {unowned}." in str(ran["result"]["next"])
