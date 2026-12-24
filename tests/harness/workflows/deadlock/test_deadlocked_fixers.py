"""Fixers blocked by each other's files are merged into one fixer, the retry of all of them (TKT-19, T7.05).

In T7.05 (2026-12-24) the Verify fixers of K08 (``inference_errors.py``, the exception) and K11 (``inference.py``,
its one raise) were each blocked by the other's file over one constructor's argument order. A blocked hand-off is never
integrated, so neither half reached the other: each got a pass of its own, and the cycle stayed. The two halves now go
to one fixer that owns both files and every ``blocked_by`` entry of the cycle, and it is told that the plan's pinned
interface wins over a request that contradicts it (TKT-3): the deadlock began with K102 asking for an argument order
the approved interface did not pin.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Tuple

import pytest
from pydantic import JsonValue

from tests.harness.workflows.helpers import DONE, RUN, calls_of, gate_commands, simulate, step
from tests.harness.workflows.routing.helpers import run_js

CASES: List[Dict[str, JsonValue]] = json.loads(
    (Path(__file__).resolve().parents[2] / "progress" / "live" / "deadlock-cases.json").read_text(encoding="utf-8")
)["cases"]
TASKS: List[Dict[str, JsonValue]] = [
    {"id": "K01", "title": "Tests", "agent": "test-writer", "depends_on": [], "files": ["tests/a.py"], "wave": 1},
    {"id": "K02", "title": "Error", "agent": "implementer", "depends_on": ["K01"], "files": ["src/a.py"], "wave": 2},
    {"id": "K03", "title": "Raise", "agent": "implementer", "depends_on": ["K01"], "files": ["src/b.py"], "wave": 2},
]
FAILED: Dict[str, JsonValue] = {
    "passed": False,
    "failures": [
        {"check": "pytest", "file": "src/a.py", "detail": "test_a fails"},
        {"check": "pytest", "file": "src/b.py", "detail": "test_b fails"},
    ],
}
ONE_FAILED: Dict[str, JsonValue] = {
    "passed": False,
    "failures": [{"check": "pytest", "file": "tests/a.py", "detail": "test_a fails"}],
}
PASSED: Dict[str, JsonValue] = {"passed": True, "failures": []}
ON_A = "The constructor of src/a.py still takes changed first."
ON_B = "The raise of src/b.py still passes changed first."
ON_TEST = "The test still builds the error with changed first."
MERGED = "FIX-K02+K03 implementer (fix)"
PINNED = "the pinned interface wins and every side follows it"


def blocked(*blockers: Tuple[str, str]) -> Dict[str, JsonValue]:
    return {
        **DONE,
        "status": "blocked",
        "blocked_by": [{"file": file, "problem": problem} for file, problem in blockers],
    }


class TestDeadlockedFixers:
    def run(self, tmp_path: Path, answers: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
        commands = gate_commands(**{"plan.py outline": step([json.dumps(TASKS)])})
        return simulate(tmp_path, RUN, commands, answers)

    def labels(self, ran: Dict[str, JsonValue]) -> List[str]:
        calls = ran["calls"]
        assert isinstance(calls, list)
        return [str(c["label"]) for c in calls if isinstance(c, dict) and c.get("agentType") != "runner"]

    def prompt(self, ran: Dict[str, JsonValue], label: str) -> str:
        return next(str(c["prompt"]) for c in calls_of(ran, "implementer") if c["label"] == label)

    @pytest.mark.parametrize("case", CASES, ids=[str(case["id"]) for case in CASES])
    def test_the_workflow_reads_a_deadlock_as_the_progress_report_does(
        self, tmp_path: Path, case: Dict[str, JsonValue]
    ) -> None:
        names = ["blockGraph", "reaches", "deadlocked", "cyclesOf"]
        given = f"{json.dumps(case['blocked'])}, {json.dumps(case['owners'])}"
        found = run_js(tmp_path, names, [], [], f"[deadlocked({given}), cyclesOf({given})]")
        assert found == [case["deadlocked"], case["cycles"]]

    def test_two_fixers_blocked_by_each_other_become_one_fixer_owning_both_files(self, tmp_path: Path) -> None:
        implementer: List[JsonValue] = [DONE, DONE, blocked(("src/b.py", ON_B)), blocked(("src/a.py", ON_A)), DONE]
        ran = self.run(tmp_path, {"implementer": implementer, "verifier": [FAILED, PASSED]})
        ordered = self.labels(ran)
        assert ordered.count("K02 implementer (fix)") == 1
        assert ordered.count("K03 implementer (fix)") == 1
        assert ordered.count(MERGED) == 1
        assert ordered.index(MERGED) < ordered.index("verifier round 2")
        prompt = self.prompt(ran, MERGED)
        assert "Files you may change: src/a.py, src/b.py." in prompt
        assert ON_A in prompt
        assert ON_B in prompt
        assert "K02 and K03 were each blocked by a file another of them owns" in prompt
        assert "plan.py task --ticket T9.99 --id <task> for K02, K03" in prompt
        assert PINNED in prompt
        runner = " ".join(str(c["prompt"]) for c in calls_of(ran, "runner"))
        assert '--task "FIX-K02+K03"' in runner
        logs = [str(line) for line in ran["logs"]] if isinstance(ran["logs"], list) else []
        assert [line for line in logs if "K02, K03 are blocked by each other's files" in line]
        assert not [line for line in logs if "retrying" in line]

    def test_a_blocking_file_outside_the_cycle_still_goes_to_its_owner_before_the_merged_fixer(
        self, tmp_path: Path
    ) -> None:
        implementer: List[JsonValue] = [
            DONE,
            DONE,
            blocked(("src/b.py", ON_B), ("tests/a.py", ON_TEST)),
            blocked(("src/a.py", ON_A)),
            DONE,
        ]
        ran = self.run(tmp_path, {"implementer": implementer, "verifier": [FAILED, PASSED]})
        ordered = self.labels(ran)
        assert ordered.index("K01 test-writer (fix)") < ordered.index(MERGED)
        assert ordered.count("K02 implementer (fix)") == 1
        assert ordered.count("K03 implementer (fix)") == 1
        test_fix = next(str(c["prompt"]) for c in calls_of(ran, "test-writer") if c["label"] == "K01 test-writer (fix)")
        assert ON_TEST in test_fix
        assert ON_A not in test_fix
        assert ON_B not in test_fix

    def test_owners_blocked_by_each_other_are_merged_once_before_the_blocked_fixer_is_retried(
        self, tmp_path: Path
    ) -> None:
        answers: Dict[str, JsonValue] = {
            "test-writer": [DONE, blocked(("src/a.py", ON_A), ("src/b.py", ON_B)), DONE],
            "implementer": [DONE, DONE, blocked(("src/b.py", ON_B)), blocked(("src/a.py", ON_A)), DONE],
            "verifier": [ONE_FAILED, PASSED],
        }
        ran = self.run(tmp_path, answers)
        ordered = self.labels(ran)
        assert ordered.count("K02 implementer (fix)") == 1
        assert ordered.count("K03 implementer (fix)") == 1
        assert ordered.count(MERGED) == 1
        fixes = [i for i, label in enumerate(ordered) if label == "K01 test-writer (fix)"]
        assert len(fixes) == 2
        assert fixes[0] < ordered.index(MERGED) < fixes[1] < ordered.index("verifier round 2")

    def test_a_fixer_sent_another_task_s_request_is_told_the_pinned_interface_wins(self, tmp_path: Path) -> None:
        implementer: List[JsonValue] = [DONE, DONE, blocked(("tests/a.py", ON_TEST)), DONE]
        ran = self.run(tmp_path, {"implementer": implementer, "verifier": [FAILED, PASSED]})
        test_fix = next(str(c["prompt"]) for c in calls_of(ran, "test-writer") if c["label"] == "K01 test-writer (fix)")
        assert PINNED in test_fix
        assert "a plan change only the person approves (TKT-3)" in test_fix
        first = self.prompt(ran, "K02 implementer (fix)")
        assert PINNED not in first
