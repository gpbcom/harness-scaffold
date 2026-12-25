"""A file ``adopt`` refuses for a refresh or for a test-writer stops the run by name (TKT-4, TKT-16, TKT-19).

In T6.13 (2026-12-24 20:01, run ``wf_e7c07ebd-64e``) K06 was blocked by ``approval.py``, merged on ``develop`` by #526
while the shared branch ``feature/tickets`` still had the old one. ``adopt`` gave it to K06, which rewrote another
ticket's merged file. ``adopt`` now refuses such a file with ``behind`` true, and the run stops asking for
``ticket_tree.py refresh``, never for a plan change.

In T5.26 (2026-12-25 10:33, run ``wf_a18738bf-e0f``) the test-writer K02 was given ``agent.py`` of ``src/``, and the
plan then failed ``check_plan.py``. ``adopt`` now refuses a file that is no test for a test-writer with ``tests_only``
true, and the run stops for the plan change that gives it to a coding task, naming the file and the reason.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue

from tests.harness.workflows.helpers import DONE, RUN, calls_of, gate_commands, simulate, step

APPROVAL = "src/hscaffold/module/board/activity/approval/approval.py"
AGENT = "src/hscaffold/engine/orchestrator/run/agent/agent.py"
PROBLEM = "It must return the steps by kind."
BEHIND_REASON = (
    "origin/develop changed it after the base of the shared branch, which lacks that change: never given to K02, "
    "whose work would rewrite develop's version. Refresh the shared branch onto develop with "
    "python3 .claude/scripts/tickets/ticket_tree.py refresh --ticket T9.99, then run the ticket again (TKT-16, TKT-19)"
)
TESTS_ONLY_REASON = (
    "no test, and K01 is a test-writer, which writes tests only: never given to it. The plan change gives it to K02, "
    "whose folder holds it, approved by the person (TKT-4, TKT-11)"
)


def blocked(name: str) -> Dict[str, JsonValue]:
    return {**DONE, "status": "blocked", "blocked_by": [{"file": name, "problem": PROBLEM}]}


def refused(name: str, reason: str, flag: str) -> Dict[str, Dict[str, JsonValue]]:
    entry: Dict[str, JsonValue] = {
        "file": name,
        "owner": "",
        "reason": reason,
        "guard": False,
        "document": False,
        "behind": flag == "behind",
        "tests_only": flag == "tests_only",
    }
    printed = {"adopted": [], "refused": [entry], "derived": [], "problems": []}
    return gate_commands(**{"ticket_tree.py adopt": step([json.dumps(printed)])})


def labels(ran: Dict[str, JsonValue], agent: str) -> List[str]:
    return [str(c["label"]) for c in calls_of(ran, agent)]


def runner_prompts(ran: Dict[str, JsonValue]) -> str:
    return "\n".join(str(c["prompt"]) for c in calls_of(ran, "runner"))


class TestRefusedAdoptions:
    def test_a_file_develop_changed_stops_the_wave_for_a_refresh(self, tmp_path: Path) -> None:
        commands = refused(APPROVAL, BEHIND_REASON, "behind")
        ran = simulate(tmp_path, RUN, commands, {"implementer": [blocked(APPROVAL), DONE]})
        assert labels(ran, "implementer") == ["K02 implementer"]
        stopped = str(ran["result"]["stopped"])
        assert stopped.startswith("Wave 2: file(s) origin/develop changed after the base of the shared branch")
        assert f"{APPROVAL} blocks K02 ({PROBLEM})" in stopped
        following = str(ran["result"]["next"])
        assert "python3 .claude/scripts/tickets/ticket_tree.py refresh --ticket T9.99" in following
        assert "no plan change" in following
        assert "No task of the approved plan owns" not in following
        assert f"{APPROVAL} changed on origin/develop after the base of the shared branch: K02 not retried" in (
            runner_prompts(ran)
        )

    def test_a_file_that_is_no_test_for_a_test_writer_stops_the_wave_for_a_plan_change(self, tmp_path: Path) -> None:
        commands = refused(AGENT, TESTS_ONLY_REASON, "tests_only")
        ran = simulate(tmp_path, RUN, commands, {"test-writer": [blocked(AGENT), DONE]})
        assert labels(ran, "test-writer") == ["K01 test-writer"]
        assert labels(ran, "implementer") == []
        stopped = str(ran["result"]["stopped"])
        assert stopped.startswith("Wave 1: file(s) that are no test blocked a test-writer, never given to it")
        assert f"{AGENT} blocks K01 ({PROBLEM}): {TESTS_ONLY_REASON}" in stopped
        following = str(ran["result"]["next"])
        assert f"Change the plan in /main/docs/tickets/T9.99/PLAN.md so that a coding task owns {AGENT}" in following
        assert "No task of the approved plan owns" not in following
        assert f"{AGENT} is no test, never given to the test-writer K01: plan change needed" in runner_prompts(ran)
