"""A blocker claim runs only a test file or a test folder below a suite, and is asked once (TKT-7, TKT-19).

In T5.26 (2026-12-25, run ``wf_a18738bf-e0f``) a worker blamed ``tests/module/ticket/run/stand_in_worker.py`` with a
problem that named ``tests/``. ``claimRunsOf`` kept that bare folder, so the blocker claims step ran
``uv run pytest "tests" -q -n 2``, the whole suite: its 54.6 KB of output was too large for the runner, which answered
``exit_code`` -1 without the closing marks, and ``runSteps`` asked the same command again, many minutes each, until the
run was stopped by hand.

Now a claim runs only a test file (``test_*.py``, its ``::`` node dropped), a folder below a top-level suite
(``tests/<suite>/<folder>``) or the convention suite, never ``tests`` or another top-level suite; and a claim whose
runner gives no exit code is asked once: the claim is not disproved, and the file goes to ``adopt`` as before.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue

from tests.harness.workflows.helpers import DONE, RUN, calls_of, gate_commands, simulate, step

STAND_IN = "tests/module/ticket/run/stand_in_worker.py"
UNCHANGED = f'ticket_tree.py unchanged --ticket T9.99 --path "{STAND_IN}"'
CUT: Dict[str, JsonValue] = {
    "exit_code": -1,
    "output": [
        "HS_STEP=unchanged",
        json.dumps({"unchanged": [STAND_IN], "changed": []}),
        "HS_EXIT_CODE=unchanged:0",
        "HS_STEP=claim0",
        "(pytest progress lines, too large to show)",
    ],
}


def blocked(problem: str) -> Dict[str, JsonValue]:
    return {**DONE, "status": "blocked", "blocked_by": [{"file": STAND_IN, "problem": problem}]}


def commands() -> Dict[str, Dict[str, JsonValue]]:
    printed = {"unchanged": [STAND_IN], "changed": []}
    adopted = {"adopted": [{"task": "K02", "file": STAND_IN}], "refused": [], "derived": [], "problems": []}
    return gate_commands(
        **{
            "ticket_tree.py unchanged": step([json.dumps(printed)]),
            "uv run pytest": step(["2 passed"]),
            "ticket_tree.py adopt": step([json.dumps(adopted)]),
        }
    )


def prompts(ran: Dict[str, JsonValue]) -> List[str]:
    return [str(c["prompt"]) for c in calls_of(ran, "runner")]


def claim_calls(ran: Dict[str, JsonValue]) -> List[str]:
    return [p for p in prompts(ran) if UNCHANGED in p]


class TestClaimTargets:
    def test_a_problem_naming_the_bare_tests_folder_runs_no_claim(self, tmp_path: Path) -> None:
        problem = "The stand-in worker hangs, so uv run pytest tests/ -q never ends."
        ran = simulate(tmp_path, RUN, commands(), {"implementer": [blocked(problem), DONE]})
        text = "\n".join(prompts(ran))
        assert 'uv run pytest "tests" ' not in text
        assert "ticket_tree.py unchanged" not in text
        assert f'ticket_tree.py adopt --ticket T9.99 --task "K02" --path "{STAND_IN}"' in text

    def test_a_problem_naming_a_top_level_suite_runs_no_claim(self, tmp_path: Path) -> None:
        problem = "Its helper is stale, so tests/module fails."
        ran = simulate(tmp_path, RUN, commands(), {"implementer": [blocked(problem), DONE]})
        text = "\n".join(prompts(ran))
        assert 'uv run pytest "tests/module" ' not in text
        assert "ticket_tree.py unchanged" not in text
        assert "ticket_tree.py adopt" in text

    def test_a_problem_naming_a_folder_below_a_suite_runs_that_folder(self, tmp_path: Path) -> None:
        problem = "Its helper is stale, so tests/module/ticket/run/ fails."
        ran = simulate(tmp_path, RUN, commands(), {"implementer": [blocked(problem), DONE]})
        assert 'uv run pytest "tests/module/ticket/run" -q -n 2' in "\n".join(claim_calls(ran))
        assert "stopped" not in ran["result"]

    def test_a_problem_naming_a_test_node_runs_its_file(self, tmp_path: Path) -> None:
        problem = "tests/module/ticket/run/test_run.py::TestRun::test_two_workers fails on the stand-in."
        ran = simulate(tmp_path, RUN, commands(), {"implementer": [blocked(problem), DONE]})
        claims = "\n".join(claim_calls(ran))
        assert 'uv run pytest "tests/module/ticket/run/test_run.py" -q -n 2' in claims
        assert "tests/module/ticket/run/test_run.py::" not in claims

    def test_a_claim_whose_runner_gives_no_exit_code_is_asked_once_and_not_disproved(self, tmp_path: Path) -> None:
        problem = "tests/module/ticket/run/test_run.py fails on the stand-in."
        answers: Dict[str, JsonValue] = {"implementer": [blocked(problem), DONE]}
        first = simulate(tmp_path, RUN, commands(), answers)
        index = next(i for i, p in enumerate(prompts(first)) if UNCHANGED in p)
        replies: List[JsonValue] = ["shell"] * index + [CUT]
        ran = simulate(tmp_path, RUN, commands(), {"implementer": [blocked(problem), DONE]}, replies=replies)
        assert len(claim_calls(ran)) == 1
        text = "\n".join(prompts(ran))
        assert f'ticket_tree.py adopt --ticket T9.99 --task "K02" --path "{STAND_IN}"' in text
        logs = "\n".join(str(line) for line in ran["logs"])
        assert "gave no exit code for the blocker claims" in logs
        assert "the claim is not disproved and is not asked again (TKT-7, TKT-19)" in logs
