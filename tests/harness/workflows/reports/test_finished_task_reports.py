"""A problem a finished task reports in a file it may not change reaches a task that can fix it (TKT-19).

T5.28's K26 (2026-12-17) ended ``done`` with line 64 of ``tests/contract/language/pack/contract.py`` in ``blocked_by``.
The workflow read that list for a blocked task only, so nobody was told, and K25 of the next wave was blocked by the
same line. Of 1,830 results read in the journals that day, 23 were ``done`` with a problem, every one lost.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue

from tests.harness.workflows.helpers import DONE, RUN, TASKS, gate_commands, simulate, step

CONTRACT = "tests/contract/language/pack/contract.py"
PROBLEM = "Line 64 reads OverrideFolder.GENERAL_STYLES, which the interface removes."
FAILED: Dict[str, JsonValue] = {
    "passed": False,
    "failures": [{"check": "pytest", "file": "src/a.py", "detail": "test_a fails"}],
}
PASSED: Dict[str, JsonValue] = {"passed": True, "failures": []}


def reporting(*files: str) -> Dict[str, JsonValue]:
    return {**DONE, "blocked_by": [{"file": f, "problem": PROBLEM} for f in files]}


def adopting(adopted: List[str], refused: List[str], derived: List[str]) -> Dict[str, Dict[str, JsonValue]]:
    printed = {
        "adopted": [{"task": "K02", "file": f} for f in adopted],
        "refused": [{"file": f, "owner": "T9.98", "reason": "held by the open ticket T9.98 (TKT-16)"} for f in refused],
        "derived": derived,
    }
    return gate_commands(**{"ticket_tree.py adopt": step([json.dumps(printed)])})


def labels(ran: Dict[str, JsonValue]) -> List[str]:
    calls = ran["calls"]
    assert isinstance(calls, list)
    return [str(c["label"]) for c in calls if isinstance(c, dict) and c.get("agentType") != "runner"]


def prompts(ran: Dict[str, JsonValue], label: str) -> List[str]:
    calls = ran["calls"]
    assert isinstance(calls, list)
    return [str(c["prompt"]) for c in calls if isinstance(c, dict) and c.get("label") == label]


class TestFinishedTaskReports:
    def test_the_owner_of_the_file_fixes_it_and_the_finished_task_is_not_run_again(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(), {"implementer": reporting("tests/a.py")})
        assert labels(ran)[:4] == ["K01 test-writer", "K02 implementer", "K01 test-writer (fix)", "verifier round 1"]
        fix = prompts(ran, "K01 test-writer (fix)")[0]
        assert PROBLEM in fix
        assert "reported by K02" in fix
        assert ran["result"]["awaitingReview"] is True

    def test_the_fix_comes_before_the_next_wave_starts(self, tmp_path: Path) -> None:
        third: Dict[str, JsonValue] = {
            **TASKS[1],
            "id": "K03",
            "agent": "frontend-implementer",
            "files": ["src/b.py"],
            "wave": 3,
        }
        commands = gate_commands(**{"plan.py outline": step([json.dumps([*TASKS, third])])})
        ran = simulate(tmp_path, RUN, commands, {"implementer": reporting("tests/a.py")})
        assert labels(ran).index("K01 test-writer (fix)") < labels(ran).index("K03 frontend-implementer")

    def test_a_file_a_later_wave_writes_waits_for_its_task(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(), {"test-writer": reporting("src/a.py")})
        assert "K02 implementer (fix)" not in labels(ran)
        assert PROBLEM in prompts(ran, "K02 implementer")[0]

    def test_a_file_no_task_owns_is_given_to_the_task_that_reported_it(self, tmp_path: Path) -> None:
        answers = {"implementer": [reporting(CONTRACT), DONE]}
        ran = simulate(tmp_path, RUN, adopting([CONTRACT], [], []), answers)
        assert labels(ran).count("K02 implementer") == 1
        fixes = prompts(ran, "K02 implementer (fix)")
        assert len(fixes) == 1
        assert f"Files you may change: src/a.py, {CONTRACT}." in fixes[0]
        assert PROBLEM in fixes[0]

    def test_a_file_adopt_refuses_stops_nothing_and_is_shown_to_the_reviewer(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, adopting([], [CONTRACT], []), {"implementer": reporting(CONTRACT)})
        assert "K02 implementer (fix)" not in labels(ran)
        assert "stopped" not in ran["result"]
        said = f"K02: reported a problem in {CONTRACT}, which no task fixed: {PROBLEM}"
        assert said in ran["result"]["assumptions"]
        assert said in prompts(ran, "reviewer round 1")[0]

    def test_the_tasks_own_file_a_derived_file_and_a_sentence_start_no_fixer(self, tmp_path: Path) -> None:
        graph = "src/.graphify/graph.svg"
        answers = {"implementer": reporting("src/a.py", graph, "n/a")}
        ran = simulate(tmp_path, RUN, adopting([], [], [graph]), answers)
        assert not [label for label in labels(ran) if label.endswith("(fix)")]

    def test_a_finished_fixer_reports_to_the_owner_in_the_same_round_once(self, tmp_path: Path) -> None:
        answers = {
            "implementer": [DONE, reporting("tests/a.py")],
            "test-writer": [DONE, reporting("src/a.py")],
            "verifier": [FAILED, PASSED],
        }
        ran = simulate(tmp_path, RUN, gate_commands(), answers)
        first = labels(ran).index("verifier round 1")
        assert labels(ran)[first : first + 4] == [
            "verifier round 1",
            "K02 implementer (fix)",
            "K01 test-writer (fix)",
            "verifier round 2",
        ]
        assert f"K01: reported a problem in src/a.py, which no task fixed: {PROBLEM}" in ran["result"]["assumptions"]
        assert not [line for line in ran["logs"] if "blocked fixer(s) once" in line]
