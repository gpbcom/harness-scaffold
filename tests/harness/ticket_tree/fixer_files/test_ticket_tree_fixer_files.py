"""A fixer may add files under its task's own folders, and integrate records them (TKT-19, TKT-3).

On 2026-12-01 two runs stopped for the person over a plan change no one needed to judge: in T1.40 the reviewer asked
that K09's base classes share a parent, which needed a new ``entities/entity_operations.py`` beside them; in T1.42
``tests/convention`` refused six Python files in one folder, and the fix moved K01's five test files into a new
``modules/`` sub-folder. Both new paths sat under folders the task already owned.

On 2026-12-24 T7.05's K84 was given by ``adopt`` two files in new folders, ``comment/comment.py`` and
``comment/exception/comment_resource_exceptions.py``: its hand-off came with the ``__init__.py`` of each new folder,
refused as new paths outside its folders, and K84 ran a third time once they were adopted too. The package marker of a
new folder a task has a file in is now the task's.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import Dict, List

import pytest

from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.plans.commands.plan_command import PlanCommand
from tests.harness.ticket_tree.fixer_files.helpers import (
    APPROVED,
    BASE_SERVICE,
    ENTITIES,
    HELD_BY_OTHER,
    MOVED,
    MOVES,
    NEW_MODULE,
    REGISTRY,
    THING,
    other_ticket_holds,
    own_paths,
    plan_files,
    planned_repo,
)
from tests.harness.ticket_tree.helpers import (
    OTHER,
    TICKET,
    TICKET_FOLDER,
    add_worktree,
    repo_root,
    run,
    run_json,
    worker_writes,
)

EVENT = f"| Fixer added {NEW_MODULE} to K01 | implementer | \N{HEAVY PLUS SIGN} added |"
MODEL = "backend/svc/src/erp_svc/model"
COMMENT = f"{MODEL}/comment"
COMMENT_FILE = f"{COMMENT}/comment.py"
COMMENT_EXCEPTIONS = f"{COMMENT}/exception/comment_resource_exceptions.py"
MARKERS = [f"{MODEL}/__init__.py", f"{COMMENT}/__init__.py", f"{COMMENT}/exception/__init__.py"]


def worker_moves(main: Path, name: str, task: str, moves: Dict[str, str]) -> None:
    """Start a worker that moves its task's files, as the fixer of T1.42 did, and hand them off."""
    worker = add_worktree(main, name)
    assert run(worker, "start").returncode == 0
    for old, new in moves.items():
        (worker / new).parent.mkdir(parents=True, exist_ok=True)
        (worker / old).rename(worker / new)
    assert run(worker, "handoff", "--task", task).returncode == 0


def adopt(main: Path, task: str, *paths: str) -> None:
    """Give ``task`` the files ``paths``, as the workflow does for a blocked task (LV-P0-02)."""
    arguments = [argument for path in paths for argument in ("--path", path)]
    adopted = run_json(main, "adopt", "--task", task, *arguments)["adopted"]
    assert isinstance(adopted, list)
    assert len(adopted) == len(paths)


def progress(main: Path) -> str:
    path = main / TICKET_FOLDER / "PROGRESS.md"
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def refused_files(result: JsonTypes.Object) -> List[str]:
    refused = result["refused"]
    assert isinstance(refused, list)
    return [str(entry["file"]) for entry in refused]


class TestTicketTreeFixerFiles:
    def test_a_new_file_beside_the_task_s_files_is_integrated_and_appended_to_its_task(self, tmp_path: Path) -> None:
        main = planned_repo(tmp_path)
        worker_writes(
            main, "w1", "K01", {BASE_SERVICE: "class BaseService(EntityOperations):\n    pass\n", NEW_MODULE: "x = 1\n"}
        )
        result = run_json(main, "integrate", "--task", "K01")
        assert result["added"] == [{"task": "K01", "file": NEW_MODULE}]
        assert result["refused"] == []
        assert (main / NEW_MODULE).read_text(encoding="utf-8") == "x = 1\n"
        assert plan_files(main, "K01")[-1] == NEW_MODULE
        assert NEW_MODULE in own_paths(main)

    def test_a_task_s_files_moved_to_a_new_sub_folder_are_integrated_and_appended(self, tmp_path: Path) -> None:
        main = planned_repo(tmp_path)
        moves = {f"{MOVES}/{name}": f"{MOVES}/modules/{name}" for name in MOVED}
        worker_moves(main, "w1", "K03", moves)
        result = run_json(main, "integrate", "--task", "K03")
        assert result["added"] == [{"task": "K03", "file": new} for new in sorted(moves.values())]
        assert result["refused"] == []
        for old, new in moves.items():
            assert not (main / old).exists()
            assert (main / new).is_file()
            assert new in plan_files(main, "K03")

    def test_a_fix_task_of_several_tasks_adds_the_path_to_the_task_whose_folder_holds_it(self, tmp_path: Path) -> None:
        main = planned_repo(tmp_path)
        worker_writes(main, "w1", "FIX-K03+K01", {NEW_MODULE: "x = 1\n"})
        result = run_json(main, "integrate", "--task", "FIX-K03+K01")
        assert result["added"] == [{"task": "K01", "file": NEW_MODULE}]
        assert NEW_MODULE in plan_files(main, "K01")
        assert NEW_MODULE not in plan_files(main, "K03")

    @pytest.mark.parametrize(
        "name",
        [
            "backend/svc/src/erp_svc/other/new.py",
            "elsewhere/new.py",
            f"{ENTITIES}/legacy/new.py",
            "new_at_the_root.py",
            f"{ENTITIES}/legacy/__init__.py",
            "backend/svc/src/erp_svc/other/__init__.py",
            "elsewhere/__init__.py",
        ],
    )
    def test_a_new_file_outside_the_task_s_folders_is_refused_with_its_whole_hand_off(
        self, tmp_path: Path, name: str
    ) -> None:
        main = planned_repo(tmp_path)
        before = plan_files(main, "K01")
        worker_writes(main, "w1", "K01", {name: "x = 1\n", BASE_SERVICE: "class BaseService:\n    x = 1\n"})
        result = run_json(main, "integrate", "--task", "K01")
        assert refused_files(result) == [name]
        assert result["added"] == []
        assert not (main / name).exists()
        assert (main / BASE_SERVICE).read_text(encoding="utf-8") == "class BaseService:\n    pass\n"
        assert plan_files(main, "K01") == before
        assert name not in own_paths(main)
        assert "Fixer added" not in progress(main)

    def test_a_new_path_another_task_owns_is_refused_with_its_owner(self, tmp_path: Path) -> None:
        main = planned_repo(tmp_path)
        worker_writes(main, "w1", "K01", {REGISTRY: "taken = 1\n"})
        result = run_json(main, "integrate", "--task", "K01")
        assert result["refused"] == [
            {"task": "K01", "file": REGISTRY, "owner": "K02", "reason": "owned by K02, not by K01 (TKT-19)"}
        ]
        assert result["added"] == []
        assert not (main / REGISTRY).exists()
        assert REGISTRY not in plan_files(main, "K01")

    def test_an_existing_file_another_task_owns_is_sent_to_its_owner(self, tmp_path: Path) -> None:
        main = planned_repo(tmp_path)
        worker_writes(main, "w1", "K01", {THING: "taken = 1\n"})
        result = run_json(main, "integrate", "--task", "K01")
        assert result["refused"] == []
        assert [(entry["file"], entry["owner"]) for entry in result["sent"]] == [(THING, "K02")]
        assert result["added"] == []
        assert (main / THING).read_text(encoding="utf-8") == "THING = 1\n"
        assert THING not in plan_files(main, "K01")

    def test_a_new_path_another_open_ticket_holds_is_refused_with_that_ticket(self, tmp_path: Path) -> None:
        main = planned_repo(tmp_path)
        other_ticket_holds(main, HELD_BY_OTHER)
        worker_writes(main, "w1", "K01", {HELD_BY_OTHER: "mine = 1\n"})
        result = run_json(main, "integrate", "--task", "K01")
        assert result["refused"] == [
            {
                "task": "K01",
                "file": HELD_BY_OTHER,
                "owner": OTHER,
                "reason": f"held by the open ticket {OTHER} (TKT-16)",
            }
        ]
        assert not (main / HELD_BY_OTHER).exists()
        assert HELD_BY_OTHER not in plan_files(main, "K01")

    def test_integrating_the_path_again_adds_it_once(self, tmp_path: Path) -> None:
        main = planned_repo(tmp_path)
        worker_writes(main, "w1", "K01", {NEW_MODULE: "x = 1\n"})
        run_json(main, "integrate", "--task", "K01")
        worker_writes(main, "w2", "K01", {NEW_MODULE: "x = 2\n"})
        again = run_json(main, "integrate", "--task", "K01")
        assert again["added"] == []
        assert again["refused"] == []
        assert (main / NEW_MODULE).read_text(encoding="utf-8") == "x = 2\n"
        assert plan_files(main, "K01").count(NEW_MODULE) == 1
        assert progress(main).count(f"Fixer added {NEW_MODULE} to K01") == 1

    def test_the_plan_still_passes_its_checks_and_keeps_its_approval(self, tmp_path: Path) -> None:
        main = planned_repo(tmp_path)
        worker_writes(main, "w1", "K01", {NEW_MODULE: "x = 1\n"})
        run_json(main, "integrate", "--task", "K01")
        text = (main / TICKET_FOLDER / "PLAN.md").read_text(encoding="utf-8")
        assert APPROVED in text.splitlines()
        assert NEW_MODULE in text.split("<details>")[0]
        script = repo_root() / ".claude" / "skills" / "ticket" / "scripts" / "check_plan.py"
        checked = subprocess.run(
            [sys.executable, str(script), TICKET, "--root", str(main)], capture_output=True, text=True, check=False
        )
        assert checked.returncode == 0, checked.stdout + checked.stderr
        assert PlanCommand(root=main).main(["check", "--ticket", TICKET]) == 0

    def test_the_events_row_is_written(self, tmp_path: Path) -> None:
        main = planned_repo(tmp_path)
        worker_writes(main, "w1", "K01", {NEW_MODULE: "x = 1\n"})
        run_json(main, "integrate", "--task", "K01")
        rows = [line for line in progress(main).splitlines() if line.endswith(EVENT)]
        assert len(rows) == 1
        assert rows[0].startswith("| 20")

    def test_a_task_the_plan_does_not_know_is_integrated_as_before(self, tmp_path: Path) -> None:
        main = planned_repo(tmp_path)
        worker_writes(main, "w1", "FIX-elsewhere/fix.py", {"elsewhere/fix.py": "x = 1\n"})
        result = run_json(main, "integrate", "--task", "FIX-elsewhere/fix.py")
        assert result["refused"] == []
        assert result["added"] == []
        assert (main / "elsewhere/fix.py").is_file()

    def test_the_package_markers_of_the_new_folders_of_a_task_s_files_are_added_to_it(self, tmp_path: Path) -> None:
        main = planned_repo(tmp_path)
        adopt(main, "K01", COMMENT_FILE, COMMENT_EXCEPTIONS)
        files = {COMMENT_FILE: "x = 1\n", COMMENT_EXCEPTIONS: "y = 1\n", **{marker: "" for marker in MARKERS}}
        worker_writes(main, "w1", "K01", {**files, BASE_SERVICE: "class BaseService:\n    x = 1\n"})
        result = run_json(main, "integrate", "--task", "K01")
        assert result["refused"] == []
        assert result["blocked_handoffs"] == []
        assert result["added"] == [{"task": "K01", "file": marker} for marker in sorted(MARKERS)]
        for name in files:
            assert (main / name).is_file()
            assert name in plan_files(main, "K01")
        assert (main / BASE_SERVICE).read_text(encoding="utf-8") == "class BaseService:\n    x = 1\n"

    def test_the_package_marker_of_a_new_folder_another_task_has_a_file_in_stays_that_task_s(
        self, tmp_path: Path
    ) -> None:
        main = planned_repo(tmp_path)
        adopt(main, "K02", COMMENT_FILE)
        adopt(main, "K01", COMMENT_EXCEPTIONS)
        worker_writes(
            main,
            "w1",
            "K01",
            {COMMENT_EXCEPTIONS: "y = 1\n", f"{COMMENT}/__init__.py": "", f"{COMMENT}/exception/__init__.py": ""},
        )
        result = run_json(main, "integrate", "--task", "K01")
        refused = result["refused"]
        assert isinstance(refused, list)
        assert [(entry["file"], entry["owner"]) for entry in refused if isinstance(entry, dict)] == [
            (f"{COMMENT}/__init__.py", "K02")
        ]
        assert result["added"] == []
        assert not (main / COMMENT_EXCEPTIONS).exists()

    def test_a_new_file_that_is_no_package_marker_in_a_new_parent_folder_is_still_refused(self, tmp_path: Path) -> None:
        main = planned_repo(tmp_path)
        adopt(main, "K01", COMMENT_EXCEPTIONS)
        worker_writes(main, "w1", "K01", {COMMENT_EXCEPTIONS: "y = 1\n", f"{COMMENT}/other.py": "z = 1\n"})
        result = run_json(main, "integrate", "--task", "K01")
        assert refused_files(result) == [f"{COMMENT}/other.py"]
        assert result["added"] == []
