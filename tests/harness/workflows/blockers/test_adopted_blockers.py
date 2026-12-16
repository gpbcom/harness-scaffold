"""A file no task of the plan owns that blocks a task is given to that task, which is retried once (LV-P0-02).

In P0, five runs stopped for a plan change on such a file, T0.06 and T0.07 on the README of a parent folder. The
workflow now runs ``ticket_tree.py adopt``, which gives the file to the blocked task in ``PLAN.md``, and retries the
task. Only a file ``adopt`` refuses (another task's, another open ticket's), or one given once that blocks again, still
stops the run (L-44).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue

from tests.harness.workflows.helpers import DONE, RUN, calls_of, gate_commands, simulate, step

README = "src/README.md"
PROBLEM = "The README names the module this task renamed."
FAILED: Dict[str, JsonValue] = {
    "passed": False,
    "failures": [{"check": "pytest", "file": "src/a.py", "detail": "test_a fails"}],
}
PASSED: Dict[str, JsonValue] = {"passed": True, "failures": []}


def blocked(*files: str) -> Dict[str, JsonValue]:
    return {**DONE, "status": "blocked", "blocked_by": [{"file": f, "problem": PROBLEM} for f in files]}


def adopt(adopted: List[str], refused: List[str], derived: List[str]) -> Dict[str, Dict[str, JsonValue]]:
    printed = {
        "adopted": [{"task": "K02", "file": f} for f in adopted],
        "refused": [{"file": f, "owner": "T9.98", "reason": "held by the open ticket T9.98 (TKT-16)"} for f in refused],
        "derived": derived,
    }
    return gate_commands(**{"ticket_tree.py adopt": step([json.dumps(printed)])})


def runner_prompts(ran: Dict[str, JsonValue]) -> str:
    return "\n".join(str(c["prompt"]) for c in calls_of(ran, "runner"))


class TestAdoptedBlockers:
    def test_a_file_no_task_owns_is_given_to_the_blocked_task_which_is_retried(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, adopt([README], [], []), {"implementer": [blocked(README), DONE]})
        assert [c["label"] for c in calls_of(ran, "implementer")] == ["K02 implementer", "K02 implementer"]
        assert "stopped" not in ran["result"]
        prompts = runner_prompts(ran)
        assert f'ticket_tree.py adopt --ticket T9.99 --task "K02" --path "{README}"' in prompts
        assert f"{README} blocked K02 and no task owned it: given to K02, retried once (LV-P0-02)" in prompts

    def test_the_retried_task_is_told_the_file_is_its_own(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, adopt([README], [], []), {"implementer": [blocked(README), DONE]})
        assert README in str(calls_of(ran, "implementer")[1]["prompt"])

    def test_a_file_adopt_refuses_still_stops_the_run_for_a_plan_change(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, adopt([], [README], []), {"implementer": [blocked(README), DONE]})
        assert [c["label"] for c in calls_of(ran, "implementer")] == ["K02 implementer"]
        assert str(ran["result"]["stopped"]).startswith("Wave 2: blocked by file(s) no task of the approved plan owns")

    def test_a_derived_file_blocks_nothing_and_the_task_is_retried(self, tmp_path: Path) -> None:
        graph = "src/.graphify/graph.svg"
        ran = simulate(tmp_path, RUN, adopt([], [], [graph]), {"implementer": [blocked(graph), DONE]})
        assert [c["label"] for c in calls_of(ran, "implementer")] == ["K02 implementer", "K02 implementer"]
        assert "stopped" not in ran["result"]
        assert "a derived file that integrate redraws" in runner_prompts(ran)

    def test_a_file_given_once_that_blocks_the_task_again_stops_the_run(self, tmp_path: Path) -> None:
        answers = {"implementer": [blocked(README), blocked(README), DONE]}
        ran = simulate(tmp_path, RUN, adopt([README], [], []), answers)
        assert [c["label"] for c in calls_of(ran, "implementer")] == ["K02 implementer", "K02 implementer"]
        assert "stopped" in ran["result"]

    def test_a_fixer_blocked_by_a_file_no_task_owns_gets_it_and_is_retried_in_the_same_round(
        self, tmp_path: Path
    ) -> None:
        answers = {"implementer": [DONE, blocked(README), DONE], "verifier": [FAILED, PASSED]}
        ran = simulate(tmp_path, RUN, adopt([README], [], []), answers)
        fixes = [c for c in calls_of(ran, "implementer") if c["label"] == "K02 implementer (fix)"]
        assert len(fixes) == 2
        assert README in str(fixes[1]["prompt"])
        assert [c["label"] for c in calls_of(ran, "verifier")] == ["verifier round 1", "verifier round 2"]
        assert "blockedBy" not in ran["result"]

    def test_the_graph_given_with_a_readme_is_the_retried_task_s_own(self, tmp_path: Path) -> None:
        graph = "src/.graphify/graph.svg"
        ran = simulate(tmp_path, RUN, adopt([graph, README], [], []), {"implementer": [blocked(README), DONE]})
        assert graph in str(calls_of(ran, "implementer")[1]["prompt"])

    def test_a_plan_the_adoption_made_wrong_is_named_before_the_person_approves_the_push(self, tmp_path: Path) -> None:
        problem = "no task owns pkg/README.md, the README of a folder the plan changes."
        printed = {
            "adopted": [{"task": "K02", "file": "pkg/code.py"}],
            "refused": [],
            "derived": [],
            "problems": [problem],
        }
        commands = gate_commands(**{"ticket_tree.py adopt": step([json.dumps(printed)])})
        ran = simulate(tmp_path, RUN, commands, {"implementer": [blocked("pkg/code.py"), DONE]})
        assert ran["result"]["planProblems"] == [problem]
        assert str(ran["result"]["next"]).startswith("First fix docs/tickets/T9.99/PLAN.md")
        assert problem in runner_prompts(ran)
