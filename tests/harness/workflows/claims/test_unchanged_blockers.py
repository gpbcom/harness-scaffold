"""A blocking file is checked before it is given to the task that names it (TKT-19, L-135).

In T6.06 (2026-12-21, run ``wf_e41789fb-715``) K07 was blocked by ``verdict.py``, "an enum outside ``enums.py``,
without ``@unique``, so tests/convention enum-placement and enum-unique fail". The file was unchanged from
``origin/develop``, ``ReleaseVerdict`` there is a Pydantic model, and the convention tests passed in the ticket's home.
Yet ``ticket_tree.py adopt`` gave the file to K07, the plan then failed ``check_plan.py`` (no task owned the README of
the folder now touched), and the run stopped for a plan change the ticket never needed.

Before a file no task owns is given on a worker's word, the workflow now asks ``ticket_tree.py unchanged`` whether the
ticket and its hand-offs left it as the ticket's base has it, and runs the check the problem names in the ticket's
home. A file that is unchanged and whose check passes is not given and stops nothing: the task is retried once, told
that the failure is in its own files. A changed file, a check that fails, or a problem that names no check is given as
before (LV-P0-02); so is the file the retried task names again.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue

from tests.harness.workflows.helpers import DONE, RUN, calls_of, gate_commands, simulate, step

VERDICT = "src/hscaffold/model/module/qa/release/verdict/verdict.py"
PROBLEM = (
    "Not my file. It declares the enum ReleaseVerdict outside enums.py and without @unique, "
    "so tests/convention enum-placement and enum-unique fail."
)
PLAN_PROBLEM = "task K02: no task owns src/hscaffold/model/module/qa/README.md, which the ticket now touches (TKT-29)."
UNCHANGED = f'ticket_tree.py unchanged --ticket T9.99 --path "{VERDICT}"'
CHECK = 'uv run pytest "tests/convention" -q -n 2'
NOTE = f"{VERDICT} is unchanged from the ticket's base"


def blocked(problem: str = PROBLEM) -> Dict[str, JsonValue]:
    return {**DONE, "status": "blocked", "blocked_by": [{"file": VERDICT, "problem": problem}]}


def commands(unchanged: bool = True, passes: bool = True) -> Dict[str, Dict[str, JsonValue]]:
    printed = {"unchanged": [VERDICT] if unchanged else [], "changed": [] if unchanged else [VERDICT]}
    adopted = {"adopted": [{"task": "K02", "file": VERDICT}], "refused": [], "derived": [], "problems": [PLAN_PROBLEM]}
    check = step(["2 passed"]) if passes else step(["FAILED tests/convention/test_repository_conventions.py"], 1)
    return gate_commands(
        **{
            "ticket_tree.py unchanged": step([json.dumps(printed)], 0 if unchanged else 1),
            "uv run pytest": check,
            "ticket_tree.py adopt": step([json.dumps(adopted)]),
        }
    )


def runner_prompts(ran: Dict[str, JsonValue]) -> str:
    return "\n".join(str(c["prompt"]) for c in calls_of(ran, "runner"))


def labels(ran: Dict[str, JsonValue]) -> List[str]:
    return [str(c["label"]) for c in calls_of(ran, "implementer")]


class TestUnchangedBlockers:
    def test_an_unchanged_file_whose_check_passes_is_not_given_and_the_task_is_retried(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, commands(), {"implementer": [blocked(), DONE]})
        assert labels(ran) == ["K02 implementer", "K02 implementer"]
        assert "stopped" not in ran["result"]
        prompts = runner_prompts(ran)
        assert UNCHANGED in prompts
        assert CHECK in prompts
        assert "ticket_tree.py adopt" not in prompts
        assert f"but {VERDICT} is unchanged from the ticket" in prompts
        assert f"base and {CHECK} passes in its home: not given, K02 retried once (TKT-19)" in prompts

    def test_the_retried_task_is_told_the_failure_is_in_its_own_files(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, commands(), {"implementer": [blocked(), DONE]})
        retry = str(calls_of(ran, "implementer")[1]["prompt"])
        assert f"{NOTE} (HEAD of its home), no hand-off of this ticket changed it" in retry
        assert "the failure you saw is in your own files" in retry
        assert "Files you may change: src/a.py.\n" in retry

    def test_a_changed_file_is_given_as_before(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, commands(unchanged=False), {"implementer": [blocked(), DONE]})
        assert labels(ran) == ["K02 implementer"]
        assert f'ticket_tree.py adopt --ticket T9.99 --task "K02" --path "{VERDICT}"' in runner_prompts(ran)
        assert str(ran["result"]["stopped"]).startswith(f"Wave 2: {VERDICT} given to K02 (ticket_tree.py adopt)")

    def test_a_check_that_fails_in_the_home_leaves_the_file_given_as_before(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, commands(passes=False), {"implementer": [blocked(), DONE]})
        assert labels(ran) == ["K02 implementer"]
        assert "ticket_tree.py adopt" in runner_prompts(ran)
        assert str(ran["result"]["stopped"]).startswith(f"Wave 2: {VERDICT} given to K02 (ticket_tree.py adopt)")

    def test_a_problem_that_names_no_check_is_given_without_asking(self, tmp_path: Path) -> None:
        problem = "Not my file. Its docstring names the old module."
        ran = simulate(tmp_path, RUN, commands(), {"implementer": [blocked(problem), DONE]})
        prompts = runner_prompts(ran)
        assert "ticket_tree.py unchanged" not in prompts
        assert "ticket_tree.py adopt" in prompts

    def test_a_task_that_names_the_file_again_after_its_retry_is_given_it(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, commands(), {"implementer": [blocked(), blocked(), DONE]})
        assert labels(ran) == ["K02 implementer", "K02 implementer"]
        prompts = runner_prompts(ran)
        assert prompts.count("ticket_tree.py unchanged") == 1
        assert f'ticket_tree.py adopt --ticket T9.99 --task "K02" --path "{VERDICT}"' in prompts
        assert str(ran["result"]["stopped"]).startswith(f"Wave 2: {VERDICT} given to K02 (ticket_tree.py adopt)")

    def test_a_finished_task_reporting_an_unchanged_file_whose_check_passes_sends_nothing(self, tmp_path: Path) -> None:
        reported = {**DONE, "blocked_by": [{"file": VERDICT, "problem": PROBLEM}]}
        ran = simulate(tmp_path, RUN, commands(), {"implementer": [reported, DONE]})
        assert labels(ran) == ["K02 implementer"]
        assert "stopped" not in ran["result"]
        assert "ticket_tree.py adopt" not in runner_prompts(ran)

    def test_a_fixer_blamed_an_unchanged_file_whose_check_passes_is_retried_without_it(self, tmp_path: Path) -> None:
        failed = {"passed": False, "failures": [{"check": "pytest", "file": "src/a.py", "detail": "test_a fails"}]}
        answers = {"implementer": [DONE, blocked(), DONE], "verifier": [failed, {"passed": True, "failures": []}]}
        ran = simulate(tmp_path, RUN, commands(), answers)
        fixes = [c for c in calls_of(ran, "implementer") if c["label"] == "K02 implementer (fix)"]
        assert len(fixes) == 2
        assert "the failure you saw is in your own files" in str(fixes[1]["prompt"])
        assert "ticket_tree.py adopt" not in runner_prompts(ran)
        assert "stopped" not in ran["result"]
