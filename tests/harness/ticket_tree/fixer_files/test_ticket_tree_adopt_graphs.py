"""``ticket_tree.py adopt`` gives a README with its folder's graph files, and checks the plan right after (L-92).

The README alone made a plan ``check_plan.py`` refuses: the push runs of T2.13 and T5.16 stopped at their gate for it,
after the person's review.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue

from bootstrap_harness.plans.plan_shared_files import PlanSharedFiles
from bootstrap_harness.tickets.tree.scope.task_scope import TaskScope
from tests.harness.ticket_tree.fixer_files.helpers import TASKS, plan_files, plan_text, planned_repo, write
from tests.harness.ticket_tree.helpers import TICKET, TICKET_FOLDER, git, run_json

README = "backend/svc/README.md"
GRAPH = ["backend/svc/.graphify/GRAPH_REPORT.md", "backend/svc/.graphify/graph.svg"]
CONTAINER_README = "backend/README.md"
NEW_PACKAGE = "backend/new"


def repo(tmp_path: Path, *readmes: str) -> Path:
    main = planned_repo(tmp_path)
    write(main, {name: "# A folder\n" for name in readmes})
    git(main, "add", "--", *readmes)
    git(main, "commit", "-q", "-m", "readmes")
    return main


def adopt(main: Path, *paths: str) -> Dict[str, JsonValue]:
    return run_json(main, "adopt", "--task", "K02", *[part for path in paths for part in ("--path", path)])


def files_of(result: Dict[str, JsonValue], key: str) -> List[str]:
    entries = result[key]
    assert isinstance(entries, list)
    return [str(entry["file"]) for entry in entries if isinstance(entry, dict)]


def give(main: Path, task: str, name: str) -> None:
    """Add a file to a task of the plan, as the planner does."""
    tasks = [{**item, "files": [*plan_files(main, str(item["id"]))]} for item in TASKS]
    for item in tasks:
        if item["id"] == task:
            item["files"] = [*plan_files(main, task), name]
    (main / TICKET_FOLDER / "PLAN.md").write_text(plan_text(TICKET, tasks), encoding="utf-8")


class TestTicketTreeAdoptGraphs:
    def test_the_plan_passes_the_check_of_the_shared_files_after_a_readme_is_given(self, tmp_path: Path) -> None:
        main = repo(tmp_path, README)
        result = adopt(main, README)
        assert files_of(result, "adopted") == [*GRAPH, README]
        assert result["problems"] == []
        assert PlanSharedFiles().check_shared_files(main, TaskScope().plan_tasks(main, TICKET)) == []

    def test_a_container_s_readme_is_given_alone(self, tmp_path: Path) -> None:
        result = adopt(repo(tmp_path, README, CONTAINER_README), CONTAINER_README)
        assert files_of(result, "adopted") == [CONTAINER_README]

    def test_a_readme_the_task_lists_already_gets_its_missing_graph(self, tmp_path: Path) -> None:
        main = repo(tmp_path, README)
        give(main, "K02", README)
        assert files_of(adopt(main, README), "adopted") == GRAPH

    def test_a_readme_whose_graph_another_task_owns_is_refused_with_that_task(self, tmp_path: Path) -> None:
        main = repo(tmp_path, README)
        give(main, "K01", "backend/svc/.graphify/")
        result = adopt(main, README)
        assert result["adopted"] == []
        refused = result["refused"]
        assert isinstance(refused, list)
        assert [(entry["file"], entry["owner"]) for entry in refused if isinstance(entry, dict)] == [(README, "K01")]
        assert README not in plan_files(main, "K02")

    def test_the_graph_of_a_readme_another_task_owns_is_not_given(self, tmp_path: Path) -> None:
        main = repo(tmp_path, README)
        give(main, "K01", README)
        result = adopt(main, README)
        assert result["adopted"] == []
        assert files_of(result, "refused") == [README]

    def test_a_problem_the_plan_did_not_have_before_is_reported_at_once(self, tmp_path: Path) -> None:
        main = repo(tmp_path, README, f"{NEW_PACKAGE}/README.md")
        problems = adopt(main, f"{NEW_PACKAGE}/code.py")["problems"]
        assert isinstance(problems, list)
        assert len(problems) == 1
        assert str(problems[0]).startswith(f"no task owns {NEW_PACKAGE}/README.md")
