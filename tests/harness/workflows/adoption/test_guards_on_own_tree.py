"""A guard test is judged on the ticket's own tree, and a file another open ticket holds never stops the run (L-221).

On 2027-01-01 T9.68 stopped in wave 3: its implementer K10 named T9.71's new ``test_model_dict.py``, written first for a
scanner not written yet, and ``test_broken_fixtures.py``, which failed on T9.71's new fixture folder. ``adopt`` refused
both as guard tests, and ``passingGuards`` ran them again with ``uv run pytest`` in the shared main checkout, where they
still failed on T9.71's unfinished work. Now the guard runs through ``checks.py --ticket <ID> --guard <path>...``, one
runner step, in the clean tree of the ticket's own changes (TKT-6, TKT-7), and a file ``adopt`` refuses as ``held`` by
another open ticket is dropped like a passing guard: the task is retried once, told not to report it again.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue

from tests.harness.workflows.helpers import DONE, RUN, calls_of, gate_commands, js_function, simulate, step

GUARD = "tests/convention/test_broken_fixtures.py"
HELD = "tests/convention/scanner/field/test_model_dict.py"
HOLDER = "T9.71"
PROBLEM = "test_every_fixture_folder_belongs_to_a_rule fails: model-dict-field has no rule"
NOTE = "fails only on another open ticket's uncommitted work in the shared checkout"
STEPS = Dict[str, Dict[str, JsonValue]]


def blocked_by(*files: str) -> Dict[str, JsonValue]:
    return {**DONE, "status": "blocked", "blocked_by": [{"file": f, "problem": PROBLEM} for f in files]}


def refused_entry(file: str, held: bool) -> Dict[str, JsonValue]:
    reason = f"held by the open ticket {HOLDER} (TKT-16)" if held else "a convention test, which no task owns"
    owner = HOLDER if held else ""
    return {"file": file, "owner": owner, "reason": reason, "guard": not held, "held": held}


def commands(refused: List[Dict[str, JsonValue]], guards_pass: bool = True) -> STEPS:
    printed = {"adopted": [], "refused": refused, "derived": []}
    guards = [str(r["file"]) for r in refused if r["guard"]]
    judged = {
        "guards": [
            {"path": g, "target": g, "passed": guards_pass, "exit_code": 0 if guards_pass else 1, "reason": "judged"}
            for g in guards
        ],
        "passed": guards_pass,
    }
    return gate_commands(**{"ticket_tree.py adopt": step([json.dumps(printed)]), "--guard": step([json.dumps(judged)])})


def runner_prompts(ran: Dict[str, JsonValue]) -> List[str]:
    return [str(c["prompt"]) for c in calls_of(ran, "runner")]


def implementer_prompts(ran: Dict[str, JsonValue]) -> List[str]:
    return [str(c["prompt"]) for c in calls_of(ran, "implementer")]


class TestGuardsOnOwnTree:
    def test_passing_guards_runs_checks_py_with_every_guard_in_one_step_and_never_pytest_in_the_home(self) -> None:
        source = js_function(RUN, "passingGuards")
        assert "guardCommandOf(files)" in source
        assert "uv run pytest" not in source
        assert source.count("runSteps(") == 1
        command = js_function(RUN, "guardCommandOf")
        assert "python3 .claude/scripts/tickets/checks.py --ticket ${ID}" in command
        assert "--guard ${JSON.stringify(f)}" in command

    def test_every_guard_of_a_wave_is_judged_in_one_checks_py_step(self, tmp_path: Path) -> None:
        other = "tests/convention/test_repository_conventions.py"
        refused = [refused_entry(GUARD, held=False), refused_entry(other, held=False)]
        ran = simulate(tmp_path, RUN, commands(refused), {"implementer": [blocked_by(GUARD, other), DONE]})
        steps = [p for p in runner_prompts(ran) if "checks.py --ticket T9.99 --guard" in p]
        assert len(steps) == 1
        assert f'--guard "{GUARD}" --guard "{other}"' in steps[0]
        assert "uv run pytest" not in steps[0]

    def test_a_guard_passing_on_the_ticket_s_own_tree_retries_the_task_told_not_to_report_it_again(
        self, tmp_path: Path
    ) -> None:
        ran = simulate(
            tmp_path, RUN, commands([refused_entry(GUARD, held=False)]), {"implementer": [blocked_by(GUARD), DONE]}
        )
        assert [c["label"] for c in calls_of(ran, "implementer")] == ["K02 implementer", "K02 implementer"]
        assert "stopped" not in ran["result"]
        retry = implementer_prompts(ran)[1]
        assert NOTE in retry
        assert f"Do not report {GUARD} in blocked_by again and do not change it" in retry

    def test_a_guard_failing_on_the_ticket_s_own_tree_still_stops_the_wave(self, tmp_path: Path) -> None:
        given = commands([refused_entry(GUARD, held=False)], guards_pass=False)
        ran = simulate(tmp_path, RUN, given, {"implementer": [blocked_by(GUARD), DONE]})
        assert [c["label"] for c in calls_of(ran, "implementer")] == ["K02 implementer"]
        assert str(ran["result"]["stopped"]).startswith("Wave 2: guard test(s) fail on the ticket's own files")
        logs = "\n".join(str(line) for line in ran["logs"])  # type: ignore[union-attr]
        assert f"the guard test {GUARD} still fails after the round's fixes, on the ticket's own tree" in logs

    def test_a_file_another_open_ticket_holds_is_dropped_and_the_task_retried_once_without_a_plan_change(
        self, tmp_path: Path
    ) -> None:
        ran = simulate(
            tmp_path, RUN, commands([refused_entry(HELD, held=True)]), {"implementer": [blocked_by(HELD), DONE]}
        )
        assert [c["label"] for c in calls_of(ran, "implementer")] == ["K02 implementer", "K02 implementer"]
        assert "stopped" not in ran["result"]
        assert "blockedBy" not in ran["result"]
        retry = implementer_prompts(ran)[1]
        assert f"the open ticket {HOLDER} holds it" in retry
        assert NOTE in retry
        assert not any("checks.py --ticket T9.99 --guard" in p for p in runner_prompts(ran))
        assert any(
            f"but the open ticket {HOLDER} holds it: not given, not a plan change" in p for p in runner_prompts(ran)
        )

    def test_the_t9_68_blockers_a_held_test_and_a_guard_passing_on_its_own_tree_stop_nothing(
        self, tmp_path: Path
    ) -> None:
        refused = [refused_entry(HELD, held=True), refused_entry(GUARD, held=False)]
        ran = simulate(tmp_path, RUN, commands(refused), {"implementer": [blocked_by(HELD, GUARD), DONE]})
        assert [c["label"] for c in calls_of(ran, "implementer")] == ["K02 implementer", "K02 implementer"]
        assert "stopped" not in ran["result"]
        steps = [p for p in runner_prompts(ran) if "checks.py --ticket T9.99 --guard" in p]
        assert len(steps) == 1
        assert f'--guard "{GUARD}"' in steps[0]
        assert f'--guard "{HELD}"' not in steps[0]
        retry = implementer_prompts(ran)[1]
        assert f"Do not report {HELD} in blocked_by again" in retry
        assert f"Do not report {GUARD} in blocked_by again" in retry

    def test_a_fixer_blocked_by_a_file_another_open_ticket_holds_is_retried_without_a_plan_change(
        self, tmp_path: Path
    ) -> None:
        failed: Dict[str, JsonValue] = {
            "passed": False,
            "failures": [{"check": "pytest", "file": "src/a.py", "detail": "test_a fails"}],
        }
        answers: Dict[str, JsonValue] = {
            "implementer": [DONE, blocked_by(HELD), DONE],
            "verifier": [failed, {"passed": True, "failures": []}],
        }
        ran = simulate(tmp_path, RUN, commands([refused_entry(HELD, held=True)]), answers)
        fixes = [c for c in calls_of(ran, "implementer") if c["label"] == "K02 implementer (fix)"]
        assert len(fixes) == 2
        assert NOTE in str(fixes[1]["prompt"])
        assert "blockedBy" not in ran["result"]
