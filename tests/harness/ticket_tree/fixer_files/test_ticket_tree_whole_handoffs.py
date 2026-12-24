"""Integrate never half-applies a hand-off with a new path out of its task's scope: nothing of it is applied (TKT-19).

On 2026-12-01 T1.12 broke twice this way. K27 created ``api/v1/runs/run_problem_builder.py``, outside its files: its
router importing that module was applied, the module was dropped, and the verifier met a ``ModuleNotFoundError``. A
fixer renamed ``service/runs/`` to ``service/agent_run/`` (``R`` lines): its edits to the importers were applied, the
renames were dropped, and six checks failed.

An existing file of another task is different (L-69): in T0.09 K16's fix came with 42 snapshots of K17, the whole
hand-off was refused twice and the fix was lost. That file is sent to its owner and the rest is applied.

A guard test no task owns is never changed by a hand-off (TKT-19): in T3.24 a fixer exempted its own file from
``tests/extension/pack/test_language_name.py``, which scans the whole source tree. Its hand-off applies nothing.

Nor is a document of the ticket its task does not list (TKT-11): in T7.07 K05's retry changed the approved
``PLAN.md``, another task's interface and files, a change only the person approves.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

from bootstrap_harness.models.json_types import JsonTypes
from tests.harness.ticket_tree.fixer_files.helpers import (
    BASE_REPOSITORY,
    BASE_SERVICE,
    NEW_MODULE,
    THING,
    own_paths,
    plan_files,
    planned_repo,
    write,
)
from tests.harness.ticket_tree.helpers import (
    TICKET,
    TICKET_FOLDER,
    add_worktree,
    git,
    repo_root,
    run,
    run_json,
    worker_writes,
)

OUTSIDE = "backend/svc/src/erp_svc/builders/problem_builder.py"
GUARD = "tests/extension/pack/test_language_name.py"
RENAMED = "backend/svc/src/erp_svc/entity/base_service.py"
SERVICE = "class BaseService:\n    pass\n"
REPOSITORY = "class BaseRepository:\n    pass\n"
IMPORTS_OUTSIDE = "from erp_svc.builders.problem_builder import build\n"
IMPORTS_RENAMED = "from erp_svc.entity.base_service import BaseService\n"


def state_folder(main: Path) -> Path:
    return main / ".git" / "erp" / TICKET


def integrated_tasks(main: Path) -> List[str]:
    state = json.loads((state_folder(main) / "state.json").read_text(encoding="utf-8"))
    return [str(task) for task in state.get("integrated") or []]


def blocked_files(result: JsonTypes.Object) -> Dict[str, List[str]]:
    blocked = result["blocked_handoffs"]
    assert isinstance(blocked, list)
    return {str(entry["task"]): [str(item["file"]) for item in entry["blocked_by"]] for entry in blocked}


def worker_renames(main: Path, name: str, task: str, moves: Dict[str, str], files: Dict[str, str]) -> Path:
    """Start a worker that renames files and edits others, as the fixer of T1.12 did, and hand it all off."""
    worker = add_worktree(main, name)
    assert run(worker, "start").returncode == 0
    for old, new in moves.items():
        (worker / new).parent.mkdir(parents=True, exist_ok=True)
        (worker / old).rename(worker / new)
    for relative, text in files.items():
        (worker / relative).write_text(text, encoding="utf-8")
    assert run(worker, "handoff", "--task", task).returncode == 0
    return worker


class TestTicketTreeWholeHandoffs:
    def test_a_hand_off_with_an_out_of_scope_new_file_applies_nothing(self, tmp_path: Path) -> None:
        main = planned_repo(tmp_path)
        worker = worker_writes(
            main, "w1", "K01", {BASE_SERVICE: IMPORTS_OUTSIDE, OUTSIDE: "def build() -> None: ...\n"}
        )
        result = run_json(main, "integrate", "--task", "K01")
        assert (main / BASE_SERVICE).read_text(encoding="utf-8") == SERVICE
        assert not (main / OUTSIDE).exists()
        assert result["integrated"] == []
        assert blocked_files(result) == {"K01": [OUTSIDE]}
        assert "K01" not in integrated_tasks(main)
        assert BASE_SERVICE not in own_paths(main)
        assert not worker.exists()

    def test_the_blocked_by_names_the_reason_and_where_the_patch_is_kept(self, tmp_path: Path) -> None:
        main = planned_repo(tmp_path)
        worker_writes(main, "w1", "K01", {BASE_SERVICE: IMPORTS_OUTSIDE, OUTSIDE: "def build() -> None: ...\n"})
        result = run_json(main, "integrate", "--task", "K01")
        blocked = result["blocked_handoffs"]
        assert isinstance(blocked, list)
        problem = str(blocked[0]["blocked_by"][0]["problem"])
        kept = state_folder(main) / "refused" / "001-K01.patch"
        assert problem.startswith("Out of the scope of K01: a new path outside the folders of K01 (TKT-19).")
        assert str(kept) in problem
        assert OUTSIDE in kept.read_text(encoding="utf-8")
        assert not list((state_folder(main) / "pending").glob("*"))
        assert result["refused"] == [
            {"task": "K01", "file": OUTSIDE, "owner": "", "reason": "a new path outside the folders of K01 (TKT-19)"}
        ]

    def test_a_hand_off_with_an_out_of_scope_rename_target_applies_nothing(self, tmp_path: Path) -> None:
        main = planned_repo(tmp_path)
        worker_renames(main, "w1", "K01", {BASE_SERVICE: RENAMED}, {BASE_REPOSITORY: IMPORTS_RENAMED})
        result = run_json(main, "integrate", "--task", "K01")
        assert (main / BASE_REPOSITORY).read_text(encoding="utf-8") == REPOSITORY
        assert (main / BASE_SERVICE).read_text(encoding="utf-8") == SERVICE
        assert not (main / RENAMED).exists()
        assert "K01" not in integrated_tasks(main)
        assert blocked_files(result) == {"K01": [RENAMED]}

    def test_a_hand_off_that_changes_an_existing_file_of_another_task_applies_the_rest(self, tmp_path: Path) -> None:
        main = planned_repo(tmp_path)
        fix = "class BaseService:\n    fixed = True\n"
        worker_writes(main, "w1", "K01", {BASE_SERVICE: fix, THING: "THING = 2\n"})
        result = run_json(main, "integrate", "--task", "K01")
        assert (main / BASE_SERVICE).read_text(encoding="utf-8") == fix
        assert (main / THING).read_text(encoding="utf-8") == "THING = 1\n"
        assert result["integrated"] == ["K01"]
        assert result["blocked_handoffs"] == []
        assert result["refused"] == []
        assert "K01" in integrated_tasks(main)
        assert THING not in own_paths(main)

    def test_the_file_sent_to_its_owner_names_the_change_to_read(self, tmp_path: Path) -> None:
        main = planned_repo(tmp_path)
        worker_writes(main, "w1", "K01", {BASE_SERVICE: "class BaseService:\n    fixed = True\n", THING: "THING = 2\n"})
        result = run_json(main, "integrate", "--task", "K01")
        sent = result["sent"]
        assert isinstance(sent, list)
        assert [(entry["task"], entry["file"], entry["owner"]) for entry in sent] == [("K01", THING, "K02")]
        kept = state_folder(main) / "applied" / "001-K01.patch"
        assert str(kept) in str(sent[0]["problem"])
        assert "THING = 2" in kept.read_text(encoding="utf-8")

    def test_a_hand_off_with_a_new_path_out_of_scope_still_applies_nothing_and_lists_both(self, tmp_path: Path) -> None:
        main = planned_repo(tmp_path)
        worker_writes(main, "w1", "K01", {BASE_SERVICE: IMPORTS_OUTSIDE, OUTSIDE: "x = 1\n", THING: "THING = 2\n"})
        result = run_json(main, "integrate", "--task", "K01")
        assert (main / BASE_SERVICE).read_text(encoding="utf-8") == SERVICE
        assert (main / THING).read_text(encoding="utf-8") == "THING = 1\n"
        assert result["integrated"] == []
        assert result["sent"] == []
        assert blocked_files(result) == {"K01": [OUTSIDE, THING]}

    def test_an_in_scope_hand_off_is_applied_as_before(self, tmp_path: Path) -> None:
        main = planned_repo(tmp_path)
        worker_writes(main, "w1", "K01", {BASE_SERVICE: "class BaseService:\n    x = 1\n", BASE_REPOSITORY: "y = 2\n"})
        result = run_json(main, "integrate", "--task", "K01")
        assert result["blocked_handoffs"] == []
        assert result["refused"] == []
        assert result["integrated"] == ["K01"]
        assert (main / BASE_SERVICE).read_text(encoding="utf-8") == "class BaseService:\n    x = 1\n"
        assert (main / BASE_REPOSITORY).read_text(encoding="utf-8") == "y = 2\n"
        assert "K01" in integrated_tasks(main)

    def test_a_fixer_s_new_file_under_its_own_folder_is_still_applied_with_the_rest(self, tmp_path: Path) -> None:
        main = planned_repo(tmp_path)
        files = {BASE_SERVICE: "from erp_svc.entities.entity_operations import x\n", NEW_MODULE: "x = 1\n"}
        worker_writes(main, "w1", "FIX-K01+K02", files)
        result = run_json(main, "integrate", "--task", "FIX-K01+K02")
        assert result["blocked_handoffs"] == []
        assert result["added"] == [{"task": "K01", "file": NEW_MODULE}]
        assert result["integrated"] == ["FIX-K01+K02"]
        assert (main / NEW_MODULE).read_text(encoding="utf-8") == "x = 1\n"
        assert (main / BASE_SERVICE).read_text(encoding="utf-8") == files[BASE_SERVICE]
        assert NEW_MODULE in plan_files(main, "K01")

    def test_the_other_hand_offs_of_the_call_are_still_integrated(self, tmp_path: Path) -> None:
        main = planned_repo(tmp_path)
        worker_writes(main, "w1", "K01", {BASE_SERVICE: IMPORTS_OUTSIDE, OUTSIDE: "def build() -> None: ...\n"})
        worker_writes(main, "w2", "K02", {THING: "THING = 2\n"})
        result = run_json(main, "integrate", "--task", "K01", "--task", "K02")
        assert result["integrated"] == ["K02"]
        assert result["remaining"] == []
        assert blocked_files(result) == {"K01": [OUTSIDE]}
        assert (main / THING).read_text(encoding="utf-8") == "THING = 2\n"
        assert integrated_tasks(main) == ["K02"]
        assert OUTSIDE not in own_paths(main)

    def test_a_retried_hand_off_within_its_scope_is_then_integrated(self, tmp_path: Path) -> None:
        main = planned_repo(tmp_path)
        worker_writes(main, "w1", "K01", {BASE_SERVICE: IMPORTS_OUTSIDE, OUTSIDE: "def build() -> None: ...\n"})
        run_json(main, "integrate", "--task", "K01")
        worker_writes(main, "w2", "K01", {BASE_SERVICE: "class BaseService:\n    x = 1\n"})
        again = run_json(main, "integrate", "--task", "K01")
        assert again["integrated"] == ["K01"]
        assert again["blocked_handoffs"] == []
        assert "K01" in integrated_tasks(main)

    def test_a_hand_off_that_changes_a_guard_test_no_task_owns_applies_nothing(self, tmp_path: Path) -> None:
        main = planned_repo(tmp_path)
        guard = (repo_root() / GUARD).read_text(encoding="utf-8")
        write(main, {GUARD: guard})
        git(main, "add", "--", GUARD)
        git(main, "commit", "-q", "-m", "guard")
        exempted = guard.replace(
            "            files.append(path)\n",
            '            if path.name != "enums.py":\n                files.append(path)\n',
        )
        assert exempted != guard
        worker_writes(main, "w1", "K01", {BASE_SERVICE: "class BaseService:\n    x = 1\n", GUARD: exempted})
        result = run_json(main, "integrate", "--task", "K01")
        assert (main / GUARD).read_text(encoding="utf-8") == guard
        assert (main / BASE_SERVICE).read_text(encoding="utf-8") == SERVICE
        assert result["integrated"] == []
        assert blocked_files(result) == {"K01": [GUARD]}
        assert "K01" not in integrated_tasks(main)

    def test_a_hand_off_that_changes_the_ticket_s_plan_applies_nothing(self, tmp_path: Path) -> None:
        main = planned_repo(tmp_path)
        plan = f"{TICKET_FOLDER}/PLAN.md"
        before = (main / plan).read_text(encoding="utf-8")
        changed = before.replace("Write the other thing and the registry.", "Write the registry only.")
        assert changed != before
        worker_writes(main, "w1", "K01", {BASE_SERVICE: IMPORTS_RENAMED, plan: changed})
        result = run_json(main, "integrate", "--task", "K01")
        assert (main / plan).read_text(encoding="utf-8") == before
        assert (main / BASE_SERVICE).read_text(encoding="utf-8") == SERVICE
        assert result["integrated"] == []
        assert blocked_files(result) == {"K01": [plan]}
        refused = result["refused"]
        assert isinstance(refused, list)
        assert [entry["owner"] for entry in refused] == [""]
        assert str(refused[0]["reason"]).startswith(f"PLAN.md, a document of the ticket {TICKET}")
        assert "K01" not in integrated_tasks(main)
