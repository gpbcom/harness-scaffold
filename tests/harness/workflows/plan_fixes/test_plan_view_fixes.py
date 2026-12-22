"""A failed ``plan view`` is fixed by drawing the view in the tree the check runs in, not the main checkout (TKT-6).

On 2026-12-22 the ``DOC-PLAN.md`` scribe sent to fix T8.05's, T9.05's and T5.09's ``plan view`` ran ``plan.py render``
in the main checkout, whose renderer carried T5.31's uncommitted change, and each next verify round failed again. Its
fix prompt now gives it ``checks.py --render-plan``, which draws the view with the renderer of the check's own tree.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue

from tests.harness.workflows.helpers import RUN, gate_commands, simulate, step

PLAN = "docs/tickets/T9.99/PLAN.md"
RUNNER = "src/hscaffold/command/run.py"
TASKS: List[Dict[str, JsonValue]] = [
    {"id": "K01", "title": "Code", "agent": "implementer", "depends_on": [], "files": [RUNNER], "wave": 1},
]
DETAIL = f"{PLAN}: the readable view is out of date. Run plan.py render --ticket T9.99."
PASSED: Dict[str, JsonValue] = {"passed": True, "failures": []}


def fix_prompts(tmp_path: Path, check: str) -> Dict[str, str]:
    commands = gate_commands(**{"plan.py outline": step([json.dumps(TASKS)])})
    failing = {"passed": False, "failures": [{"check": check, "file": PLAN, "detail": DETAIL}]}
    ran = simulate(tmp_path, RUN, commands, {"verifier": [failing, PASSED]})
    calls = ran["calls"]
    assert isinstance(calls, list)
    labels = [str(call["label"]) for call in calls if isinstance(call, dict)]
    start, end = labels.index("verifier round 1"), labels.index("verifier round 2")
    return {
        str(call["label"]): str(call["prompt"])
        for call in calls[start + 1 : end]
        if isinstance(call, dict) and str(call["label"]).endswith("(fix)")
    }


class TestPlanViewFixes:
    def test_the_scribe_draws_a_failed_plan_view_with_render_plan_never_in_the_main_checkout(
        self, tmp_path: Path
    ) -> None:
        prompts = fix_prompts(tmp_path, "plan view")
        assert sorted(prompts) == ["DOC-PLAN.md scribe (fix)"]
        prompt = prompts["DOC-PLAN.md scribe (fix)"]
        assert "python3 .claude/scripts/tickets/checks.py --ticket T9.99 --render-plan" in prompt
        assert "Never run plan.py render in the main checkout" in prompt

    def test_another_failure_of_the_plan_gets_no_render_plan_note(self, tmp_path: Path) -> None:
        prompt = fix_prompts(tmp_path, "ticket refs")["DOC-PLAN.md scribe (fix)"]
        assert "--render-plan" not in prompt

    def test_the_scribe_s_definition_names_render_plan_for_a_failed_plan_view(self) -> None:
        text = (Path(__file__).resolve().parents[4] / ".claude" / "agents" / "scribe.md").read_text(encoding="utf-8")
        assert "checks.py --ticket <ID> --render-plan" in text
