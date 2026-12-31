"""A failing file no task of the plan owns is judged by a task, and a failure nobody can take is named (TKT-19).

In T4.11 (2026-12-17) a wizard test took GitLab as its example of a tool without an adapter, and the ticket built that
adapter. The verdict filed the failure under ``tests``, no task owned the test, and the failure was only logged: the
run spent a second check round of eleven minutes on it, then stopped with "no failure has an owner", and its result
named neither the test nor what to do.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

import pytest
from pydantic import JsonValue

from tests.harness.workflows.helpers import DONE, RUN, calls_of, gate_commands, simulate, step

WIZARD = "tests/module/setup/wizard/step/management/test_step.py"
LOGGED = "hscaffold.module.setup.wizard.step.management.management:step.py:125 Step 3 done in src/never/named.py:3"
NODE = f"{WIZARD}::TestManagementToolStep::test_the_adapter_not_built_yet_is_said_but_the_tool_is_kept"
DETAIL = (
    f"INFO     {LOGGED}\n"
    "=========================== short test summary info ============================\n"
    f"FAILED {NODE} - assert '(adapter arrives in a later release)' in \"Step 3 of 5\""
)
PASSED: Dict[str, JsonValue] = {"passed": True, "failures": []}
PROBLEM = "The test needs a tool without an adapter: give it a registry without one."


def failed(file: str, detail: str, environment: bool = False) -> Dict[str, JsonValue]:
    failure = {"check": "pytest", "file": file, "detail": detail, "environment": environment}
    return {"passed": False, "failures": [failure]}


def blocked(file: str) -> Dict[str, JsonValue]:
    return {**DONE, "status": "blocked", "blocked_by": [{"file": file, "problem": PROBLEM}]}


def adopting(adopted: List[str], refused: List[str]) -> Dict[str, Dict[str, JsonValue]]:
    printed = {
        "adopted": [{"task": "K02", "file": f} for f in adopted],
        "refused": [{"file": f, "owner": "T9.98", "reason": "held by the open ticket T9.98 (TKT-16)"} for f in refused],
        "derived": [],
    }
    return gate_commands(**{"ticket_tree.py adopt": step([json.dumps(printed)])})


def labels(ran: Dict[str, JsonValue], agent_type: str) -> List[str]:
    return [str(c["label"]) for c in calls_of(ran, agent_type)]


def events(ran: Dict[str, JsonValue]) -> str:
    return "\n".join(str(c["prompt"]) for c in calls_of(ran, "runner") if " event --ticket " in str(c["prompt"]))


class TestJudgedFailures:
    def test_a_test_no_task_owns_goes_to_the_implementer_of_the_last_wave(self, tmp_path: Path) -> None:
        answers = {"verifier": [failed("tests", DETAIL), PASSED]}
        ran = simulate(tmp_path, RUN, gate_commands(), answers)
        assert labels(ran, "implementer") == ["K02 implementer", "K02 implementer (fix)"]
        prompt = str(calls_of(ran, "implementer")[1]["prompt"])
        assert f'"file":"{WIZARD}"' in prompt
        assert "decide which one is wrong" in prompt
        assert "Never weaken, skip or delete a test" in prompt
        # The stand-in verifier's verdict names no selection, so one more full run comes before the code review (TKT-6).
        assert labels(ran, "verifier") == ["verifier round 1", "verifier round 2", "verifier full before code review"]
        assert f"failing files no task of the plan owns: {WIZARD}. K02 judges them" in events(ran)

    def test_an_out_of_date_test_is_given_to_the_judge_which_is_retried_once(self, tmp_path: Path) -> None:
        answers = {"implementer": [DONE, blocked(WIZARD), DONE], "verifier": [failed("tests", DETAIL), PASSED]}
        ran = simulate(tmp_path, RUN, adopting([WIZARD], []), answers)
        assert labels(ran, "implementer") == ["K02 implementer", "K02 implementer (fix)", "K02 implementer (fix)"]
        retried = str(calls_of(ran, "implementer")[2]["prompt"])
        assert f"Files you may change: src/a.py, {WIZARD}." in retried
        assert "stopped" not in ran["result"]

    def test_a_test_adopt_refuses_stops_the_run_for_a_plan_change_that_names_it(self, tmp_path: Path) -> None:
        answers = {"implementer": [DONE, blocked(WIZARD)], "verifier": [failed("tests", DETAIL), PASSED]}
        ran = simulate(tmp_path, RUN, adopting([], [WIZARD]), answers)
        assert labels(ran, "verifier") == ["verifier round 1"]
        assert ran["result"]["blockedBy"] == [{"task": "K02", "file": WIZARD, "problem": PROBLEM}]
        assert f"No task of the approved plan owns {WIZARD}." in str(ran["result"]["next"])

    def test_a_judged_failure_goes_in_the_same_round_as_the_owned_ones(self, tmp_path: Path) -> None:
        owned: JsonValue = {
            "check": "mypy",
            "file": "tests/a.py",
            "detail": "tests/a.py:3: error",
            "environment": False,
        }
        both = failed("tests", DETAIL)
        assert isinstance(both["failures"], list)
        both["failures"].append(owned)
        ran = simulate(tmp_path, RUN, gate_commands(), {"verifier": [both, PASSED]})
        assert labels(ran, "test-writer") == ["K01 test-writer", "K01 test-writer (fix)"]
        assert labels(ran, "implementer") == ["K02 implementer", "K02 implementer (fix)"]
        # The stand-in verifier's verdict names no selection, so one more full run comes before the code review (TKT-6).
        assert len(labels(ran, "verifier")) == 3

    def test_a_captured_log_line_names_no_file_to_judge(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(), {"verifier": [failed("tests", f"ERROR    {LOGGED}")]})
        assert labels(ran, "implementer") == ["K02 implementer"]

    def test_a_failure_that_names_no_file_is_named_in_the_result_and_the_events(self, tmp_path: Path) -> None:
        ran = simulate(
            tmp_path, RUN, gate_commands(), {"verifier": [failed("tests", "INFO     a\nKilled by signal 9")]}
        )
        assert labels(ran, "verifier") == ["verifier round 1"]
        assert labels(ran, "implementer") == ["K02 implementer"]
        assert "no task can take 1 failure(s)" in str(ran["result"]["stopped"])
        assert "pytest tests: Killed by signal 9" in str(ran["result"]["stopped"])
        assert "The checks still fail: pytest tests: Killed by signal 9" in str(ran["result"]["next"])
        assert "1 failure(s) name no file, so no task could take them: pytest tests: Killed by signal 9" in events(ran)

    def test_a_failure_left_after_the_last_round_is_named_in_the_result(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(), {"verifier": [failed("tests", DETAIL)]})
        assert f"The checks still fail: pytest tests: FAILED {NODE}" in str(ran["result"]["next"])

    @pytest.mark.parametrize("file", ["tests", WIZARD])
    def test_a_failure_of_the_environment_is_judged_by_no_one(self, tmp_path: Path, file: str) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(), {"verifier": [failed(file, DETAIL, environment=True)]})
        assert labels(ran, "implementer") == ["K02 implementer"]
        assert str(ran["result"]["next"]).startswith("Fix the environment")
