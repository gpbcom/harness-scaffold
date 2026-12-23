"""A plan past K99 runs as one of K01 to K99: each task reads its approved brief, and a failure naming it reaches it.

T7.05's approved plan grew from K99 to K115 on 2026-12-23. ``ticket-run.js`` read only two digits: K100 would have
been given the brief of the workflow's copy instead of ``plan.py task``, and a failure naming K100 would have reached
no task.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import pytest
from pydantic import JsonValue

from tests.harness.workflows.routing.helpers import ROUTING_CONSTANTS, ROUTING_FUNCTIONS, run_js

TASKS: List[Dict[str, JsonValue]] = [
    {"id": task_id, "title": task_id, "agent": "implementer", "wave": 1, "files": [f"src/{task_id.lower()}.py"]}
    for task_id in ("K10", "K99", "K100", "K115")
]
STUBS = "globalThis.ID = 'T9.99', globalThis.GUARD_TESTS = 'guard', globalThis.homeText = () => 'home', "


class TestTaskIdsPastK99:
    @pytest.mark.parametrize("task_id", ["K10", "K99", "K100", "K115"])
    def test_every_task_reads_its_approved_brief(self, tmp_path: Path, task_id: str) -> None:
        task = next(t for t in TASKS if t["id"] == task_id)
        expression = f"({STUBS}workerPrompt({task}, ''))"
        prompt = run_js(tmp_path, ["workerPrompt"], [], TASKS, expression)
        assert isinstance(prompt, str)
        assert f"plan.py task --ticket T9.99 --id {task_id} " in prompt
        assert "Brief: " not in prompt

    def test_a_fix_task_keeps_its_brief_in_the_prompt(self, tmp_path: Path) -> None:
        fix = {"id": "FIX-src/a.py", "title": "Fix", "files": ["src/a.py"], "brief": "Fix it.", "done_when": "done"}
        prompt = run_js(tmp_path, ["workerPrompt"], [], TASKS, f"({STUBS}workerPrompt({fix}, ''))")
        assert isinstance(prompt, str)
        assert "Brief: Fix it." in prompt

    @pytest.mark.parametrize(
        ("item", "owners"),
        [
            ({"check": "K100 tests", "file": ""}, ["K100"]),
            ({"check": "K115 and K99", "file": ""}, ["K115", "K99"]),
            ({"check": "pytest", "file": "", "detail": "K100 left a stub"}, ["K100"]),
        ],
    )
    def test_a_failure_that_names_a_task_past_k99_reaches_it(
        self, tmp_path: Path, item: Dict[str, str], owners: List[str]
    ) -> None:
        found = run_js(tmp_path, ROUTING_FUNCTIONS, ROUTING_CONSTANTS, TASKS, f"ownersOf({item}).map(t => t.id)")
        assert found == owners
