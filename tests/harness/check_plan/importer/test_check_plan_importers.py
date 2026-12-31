"""``check_plan.py`` refuses a plan whose changed public name has an importer no task owns, inside the areas (TKT-4).

The runs of the last phases stopped again and again on a file no task of the approved plan owned, most often a caller of
a name the ticket changed.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue

from tests.harness.check_plan.helpers import (
    APPROVED,
    TICKET_ID,
    a_task,
    run_script,
    sample_tasks,
    write_plan,
)

GRAPH = "docs/specs/00-vision/roadmap/phases/gantt/ticket-graph.json"
SOURCE = "src/hscaffold/demo/guard.py"
CHANGED = "hscaffold.demo.guard.Guard"


def tree(root: Path, area: str = "src/hscaffold/demo/, tests/demo/") -> None:
    used = "from hscaffold.demo.guard import Guard\n"
    files = {
        SOURCE: (
            "class Guard:\n    def check(self) -> None:\n        pass\n\n"
            "    def name(self) -> str:\n        return ''\n"
        ),
        "src/hscaffold/demo/__init__.py": used,
        "src/hscaffold/demo/flow.py": f"{used}Guard().check()\n",
        "tests/demo/test_named.py": "from hscaffold.demo import Guard\nGuard().name()\n",
        "src/hscaffold/other/caller.py": f"{used}Guard().check()\n",
        GRAPH: json.dumps({"tickets": {TICKET_ID: {"deps": [], "area": area}}}),
    }
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def plan(root: Path, changes: List[str], *owned: str) -> subprocess.CompletedProcess[str]:
    tasks: List[Dict[str, JsonValue]] = sample_tasks()
    tasks.append({**a_task("K08", "doc-writer", 3, files=[SOURCE, *owned]), "changes": list(changes)})
    write_plan(root, APPROVED, tasks)
    return run_script(TICKET_ID, "--root", str(root))


class TestCheckPlanImporters:
    def test_an_importer_inside_the_areas_with_no_owner_refuses_the_plan(self, tmp_path: Path) -> None:
        tree(tmp_path)
        ran = plan(tmp_path, [CHANGED])
        assert ran.returncode == 1
        assert "src/hscaffold/demo/flow.py imports Guard, which task K08 changes, and no task owns it" in ran.stdout
        assert "tests/demo/test_named.py imports Guard" in ran.stdout
        assert "src/hscaffold/other/caller.py" not in ran.stdout

    def test_owned_importers_pass(self, tmp_path: Path) -> None:
        tree(tmp_path)
        ran = plan(tmp_path, [CHANGED], "src/hscaffold/demo/flow.py", "tests/demo/", "src/hscaffold/demo/__init__.py")
        assert (ran.returncode, ran.stdout) == (0, "")

    def test_a_method_asks_only_for_the_files_that_call_it(self, tmp_path: Path) -> None:
        tree(tmp_path)
        ran = plan(tmp_path, [f"{CHANGED}.check"])
        assert "src/hscaffold/demo/flow.py imports Guard.check" in ran.stdout
        assert "tests/demo/test_named.py" not in ran.stdout

    def test_an_importer_outside_the_areas_is_a_warning(self, tmp_path: Path) -> None:
        tree(tmp_path)
        assert (
            plan(
                tmp_path, [CHANGED], "src/hscaffold/demo/flow.py", "tests/demo/", "src/hscaffold/demo/__init__.py"
            ).returncode
            == 0
        )
        warned = run_script(TICKET_ID, "--root", str(tmp_path), "--warnings")
        assert warned.returncode == 0
        assert "src/hscaffold/other/caller.py imports Guard" in warned.stdout
        assert "outside the ticket's areas" in warned.stdout

    def test_a_name_the_tree_does_not_hold_is_refused(self, tmp_path: Path) -> None:
        tree(tmp_path)
        ran = plan(tmp_path, ["hscaffold.demo.guard.Missing"])
        assert "names hscaffold.demo.guard.Missing, no public class or function" in ran.stdout

    def test_a_plan_that_lists_no_change_is_not_judged(self, tmp_path: Path) -> None:
        tree(tmp_path)
        ran = plan(tmp_path, [])
        assert (ran.returncode, ran.stdout) == (0, "")
