"""``check_plan.py`` refuses a plan that leaves a project README, its graph or a lock file to the wrong task (LV-P0-02).

In P0 five runs stopped for a plan change on a file no task owned, and T0.05's plan gave
``src/hscaffold/core/terminal/README.md`` to K08 but its graph to nobody. A container folder's README is left out: it is
shared by every ticket below it, and ``ticket_tree.py adopt`` gives it to a task that needs it at run time.
"""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue

from bootstrap_harness.plans.plan_checker import PlanChecker
from bootstrap_harness.plans.plan_shared_files import PlanSharedFiles
from tests.harness.check_plan.helpers import APPROVED, TICKET_ID, a_task

FILES: Dict[str, str] = {
    "pkg/README.md": "# pkg\n",
    "pkg/code.py": "X = 1\n",
    "group/README.md": "# group\n",
    "group/inner/README.md": "# inner\n",
    "group/inner/code.py": "Y = 1\n",
}


def a_repository(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    for name, text in FILES.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text, encoding="utf-8")
    subprocess.run(["git", "init", "-q", "-b", "develop"], cwd=root, check=True)
    subprocess.run(["git", "add", "-A"], cwd=root, check=True)
    return root


def tasks(*files: List[str]) -> List[Dict[str, JsonValue]]:
    return [a_task(f"K0{index + 1}", "implementer", 1, files=list(names)) for index, names in enumerate(files)]


def problems(root: Path, plan: List[Dict[str, JsonValue]]) -> List[str]:
    return PlanSharedFiles().check_shared_files(root, plan)  # type: ignore[arg-type]


class TestCheckPlanSharedFiles:
    def test_a_project_readme_no_task_owns_is_refused(self, tmp_path: Path) -> None:
        found = problems(a_repository(tmp_path), tasks(["pkg/code.py"]))
        assert found == [
            "no task owns pkg/README.md, the README of a folder the plan changes: give it and pkg/.graphify/ to the "
            "doc-writer task after the code (TKT-29, LV-P0-02)."
        ]

    def test_a_readme_owned_without_its_graph_is_refused(self, tmp_path: Path) -> None:
        found = problems(a_repository(tmp_path), tasks(["pkg/code.py"], ["pkg/README.md"]))
        assert found == [
            "K02 owns pkg/README.md but not pkg/.graphify/: the task that updates a README redraws its graph "
            "(TKT-29, LV-P0-02)."
        ]

    def test_a_readme_and_its_graph_owned_by_one_task_pass(self, tmp_path: Path) -> None:
        plan = tasks(["pkg/code.py"], ["pkg/README.md", "pkg/.graphify/"])
        assert problems(a_repository(tmp_path), plan) == []

    def test_a_container_s_readme_is_never_required(self, tmp_path: Path) -> None:
        plan = tasks(["group/inner/code.py"], ["group/inner/README.md", "group/inner/.graphify/"])
        assert problems(a_repository(tmp_path), plan) == []

    def test_a_manifest_and_its_lock_file_owned_by_different_tasks_are_refused(self, tmp_path: Path) -> None:
        found = problems(a_repository(tmp_path), tasks(["pyproject.toml"], ["uv.lock"]))
        assert found == [
            "pyproject.toml belongs to K01 and uv.lock to K02: the task that changes pyproject.toml rewrites "
            "uv.lock, so give both to it (TKT-4, LV-P0-02)."
        ]

    def test_a_manifest_with_its_lock_file_or_alone_passes(self, tmp_path: Path) -> None:
        root = a_repository(tmp_path)
        assert problems(root, tasks(["pyproject.toml", "uv.lock"])) == []
        assert problems(root, tasks(["pyproject.toml"])) == []

    def test_the_ticket_s_own_documents_need_no_readme(self, tmp_path: Path) -> None:
        assert problems(a_repository(tmp_path), tasks([f"docs/tickets/{TICKET_ID}/notes.md"])) == []

    def test_check_plan_reports_the_shared_files(self, tmp_path: Path) -> None:
        root = a_repository(tmp_path)
        plan = root / "docs" / "tickets" / TICKET_ID / "PLAN.md"
        plan.parent.mkdir(parents=True)
        block = '[{"id": "K01", "title": "Code", "agent": "implementer", "depends_on": [], "files": ["pkg/code.py"], '
        block += '"brief": "Do it.", "done_when": "It works.", "wave": 1}]'
        plan.write_text(f"# Plan\n\n{APPROVED}\n\n```json\n{block}\n```\n", encoding="utf-8")
        assert any("no task owns pkg/README.md" in problem for problem in PlanChecker().check_plan(plan, 1))
