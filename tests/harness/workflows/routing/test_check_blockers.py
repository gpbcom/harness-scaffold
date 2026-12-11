"""A fixer blocked by a check that names a plan file reaches that file's owner (REQ-T06-10, D47)."""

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


def blocked_by_check(problem: str) -> Dict[str, JsonValue]:
    return {**DONE, "status": "blocked", "blocked_by": [{"file": "pytest", "problem": problem}]}


def labels(ran: Dict[str, JsonValue]) -> List[str]:
    calls = ran["calls"]
    assert isinstance(calls, list)
    return [str(c["label"]) for c in calls if isinstance(c, dict) and c.get("agentType") != "runner"]


class TestCheckBlockers:
    def test_a_check_blocker_naming_a_plan_file_reaches_its_owner_before_the_retry(self, tmp_path: Path) -> None:
        problem = "tests/a.py::TestA::test_a imports a renamed helper"
        answers = {"implementer": [DONE, blocked_by_check(problem), DONE], "verifier": [FAILED, PASSED]}
        ran = simulate(tmp_path, RUN, gate_commands(), answers)
        ordered = labels(ran)
        fix = ordered.index("K02 implementer (fix)")
        owner = ordered.index("K01 test-writer (fix)")
        retry = ordered.index("K02 implementer (fix)", fix + 1)
        second = ordered.index("verifier round 2")
        assert fix < owner < retry < second

    def test_the_run_does_not_stop_for_a_plan_change_when_the_check_names_a_plan_file(self, tmp_path: Path) -> None:
        problem = "tests/a.py::TestA::test_a imports a renamed helper"
        answers = {"implementer": [DONE, blocked_by_check(problem), DONE], "verifier": [FAILED, PASSED]}
        ran = simulate(tmp_path, RUN, gate_commands(), answers)
        assert "stopped" not in ran["result"]

    def test_a_check_blocker_naming_no_plan_file_still_stops_the_run_for_a_plan_change(self, tmp_path: Path) -> None:
        answers = {"implementer": [DONE, blocked_by_check("the suite is too slow")], "verifier": [FAILED, FAILED]}
        ran = simulate(tmp_path, RUN, gate_commands(), answers)
        assert [c["label"] for c in calls_of(ran, "verifier")] == ["verifier round 1"]
        stopped = str(ran["result"]["stopped"])
        assert stopped.startswith("Verify: blocked by file(s) no task of the approved plan owns, not retried (TKT-19)")
        assert "K01 test-writer (fix)" not in labels(ran)
