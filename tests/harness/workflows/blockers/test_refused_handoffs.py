"""A hand-off integrate refused as a whole blocks its task: its owner fixes the path, or the run stops (TKT-19, L-44).

On 2026-12-01 T1.12 broke twice because integrate applied part of a hand-off and dropped the paths out of its task's
scope: K27's router without the module it imports, and a fixer's edits to the importers without the renames that made
their folder. ``ticket_tree.py integrate`` now applies nothing of such a hand-off and prints it under
``blocked_handoffs``; the run must treat its task as blocked by those paths.

An existing file of another task is only left out (L-69): integrate applies the rest, prints the file under ``sent``,
and the run sends it to its owner without retrying the task.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue

from tests.harness.workflows.helpers import RUN, TREE, calls_of, gate_commands, simulate, step

NEW = "src/builders/problem_builder.py"
FIXER = "FIX-K02+K01"
FAILED: Dict[str, JsonValue] = {
    "passed": False,
    "failures": [{"check": "pytest", "file": "src/a.py tests/a.py", "detail": "test_a fails"}],
}


def problem(task: str) -> str:
    reason = f"a new path outside the folders of {task} (TKT-19)"
    return f"Out of the scope of {task}: {reason}. Nothing of its hand-off was applied."


def refused(task: str, files: List[str]) -> Dict[str, JsonValue]:
    blocked = [{"task": task, "blocked_by": [{"file": f, "problem": problem(task)} for f in files]}]
    printed = {"integrated": [], "refused": [], "added": [], "blocked_handoffs": blocked, "tree": TREE}
    return step([json.dumps(printed)])


def sent(task: str, file: str, owner: str) -> Dict[str, JsonValue]:
    entry = {"task": task, "file": file, "owner": owner, "problem": f"{task} changed this file of {owner}."}
    printed = {"integrated": [task], "refused": [], "added": [], "blocked_handoffs": [], "sent": [entry], "tree": TREE}
    return step([json.dumps(printed)])


def labels(ran: Dict[str, JsonValue]) -> List[str]:
    calls = ran["calls"]
    assert isinstance(calls, list)
    return [str(c["label"]) for c in calls if isinstance(c, dict) and c.get("agentType") != "runner"]


class TestRefusedHandoffs:
    def test_a_refused_hand_off_with_a_path_no_task_owns_stops_the_wave_for_a_plan_change(self, tmp_path: Path) -> None:
        commands = gate_commands(**{"ticket_tree.py integrate": refused("K02", [NEW])})
        ran = simulate(tmp_path, RUN, commands, {})
        assert [c["label"] for c in calls_of(ran, "implementer")] == ["K02 implementer"]
        assert calls_of(ran, "verifier") == []
        stopped = str(ran["result"]["stopped"])
        assert stopped.startswith("Wave 2: blocked by file(s) no task of the approved plan owns, not retried (TKT-19)")
        assert f"{NEW} blocks K02 ({problem('K02')})" in stopped
        assert ran["result"]["blockedBy"] == [{"task": "K02", "file": NEW, "problem": problem("K02")}]
        assert f"No task of the approved plan owns {NEW}." in str(ran["result"]["next"])
        assert [
            line for line in ran["logs"] if f"nothing of the hand-off of K02 applied, out of its scope: {NEW}" in line
        ]

    def test_a_refused_hand_off_with_another_task_s_file_goes_to_its_owner_then_one_retry(self, tmp_path: Path) -> None:
        commands = gate_commands(**{"ticket_tree.py integrate": refused("K02", ["tests/a.py"])})
        ran = simulate(tmp_path, RUN, commands, {})
        ordered = labels(ran)
        first = ordered.index("K02 implementer")
        owner = ordered.index("K01 test-writer (fix)")
        retry = ordered.index("K02 implementer", first + 1)
        assert first < owner < retry
        prompts = [str(c["prompt"]) for c in calls_of(ran, "implementer")]
        assert "Your first hand-off was refused as a whole" in prompts[1]
        assert str(ran["result"]["stopped"]) == "Wave 2: K02 not done after one retry"

    def test_a_fixer_s_refused_hand_off_with_a_path_no_task_owns_stops_the_run_for_a_plan_change(
        self, tmp_path: Path
    ) -> None:
        commands = {f'--task "{FIXER}"': refused(FIXER, [NEW]), **gate_commands()}
        ran = simulate(tmp_path, RUN, commands, {"verifier": FAILED})
        assert f"{FIXER} implementer (fix)" in labels(ran)
        assert [c["label"] for c in calls_of(ran, "verifier")] == ["verifier round 1"]
        assert calls_of(ran, "reviewer") == []
        stopped = str(ran["result"]["stopped"])
        assert stopped.startswith("Verify: blocked by file(s) no task of the approved plan owns, not retried (TKT-19)")
        assert f"{NEW} blocks {FIXER}" in stopped
        assert f"No task of the approved plan owns {NEW}." in str(ran["result"]["next"])
        assert ran["result"]["done"] is False

    def test_a_file_left_out_of_an_applied_hand_off_goes_to_its_owner_without_a_retry(self, tmp_path: Path) -> None:
        commands = {'--task "K02"': sent("K02", "tests/a.py", "K01"), **gate_commands()}
        ran = simulate(tmp_path, RUN, commands, {})
        ordered = labels(ran)
        assert ordered.count("K02 implementer") == 1
        assert ordered.index("K02 implementer") < ordered.index("K01 test-writer (fix)")
        fixes = [str(c["prompt"]) for c in calls_of(ran, "test-writer") if c["label"] == "K01 test-writer (fix)"]
        assert "K02 changed this file of K01." in fixes[0]
        assert "Wave 2: 1 file(s) left out of hand-offs go to their owners (L-69)" in ran["logs"]
        assert "stopped" not in ran["result"]
