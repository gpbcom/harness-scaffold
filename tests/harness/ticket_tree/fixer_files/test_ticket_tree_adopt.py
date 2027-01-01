"""``ticket_tree.py adopt`` gives a blocked task the files no task of the plan owns (LV-P0-02).

In P0 five runs stopped for a plan change on such a file, T0.06 and T0.07 on the README of a parent folder. The
workflow now gives the file to the task in ``PLAN.md``, with an event, and retries it. A file another task owns, or
another open ticket holds, is refused, and so is a guard test no task owns (TKT-19): in T3.24 the fixer K06 was given
``tests/extension/pack/test_language_name.py``, which scans the whole source tree, and exempted its own file from it.
A path that names no file or folder of the repository is never a guard test, and with ``--present-only`` it is listed
under ``absent`` instead of given (T3.28): K14 named a path the Python pack's skeleton writes into a user's project,
under ``tests/convention/``, and the run stopped on it as a guard while K07's own test was failing.

A document of the ticket (``PLAN.md``, ``TICKET.md``, those of the scribe and the explainer) is never given to a task
(TKT-11): in T7.07 K05 named ``PLAN.md`` as its blocker, ``adopt`` gave it the approved plan, and its retry changed
another task's interface and files. The change is the person's to approve.

A file ``origin/develop`` changed after the shared branch's base is never given (TKT-16, TKT-19): in T6.13 K06 was given
``approval.py``, merged on ``develop`` by #526 while ``feature/tickets`` still had the old one, and rewrote another
ticket's merged file. ``adopt`` refuses it with ``behind`` true, and the shared branch is refreshed onto develop.

A test-writer is never given a file that is no test (TKT-4, TKT-19): in T5.26 the test-writer K02 was given
``agent.py`` of ``src/``. ``adopt`` refuses it with ``tests_only`` true, naming the tasks whose folder holds it, and
a fix task of a test-writer and a coding task gives it to the coding task.

A fix task the Verify round made for a failing file no task owns (``FIX-<file>``) is given a file no task owns, as the
ticket's own file, under the same checks (TKT-19): in T9.47 the fix task of the failing
``tests/layout/documentation/manual/help/test_coverage.py`` was blocked by a manual page no task owned, and ``adopt``
refused it only because the fix task was no task of the plan.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import pytest

from bootstrap_harness.checks.check_repository import CheckRepository
from bootstrap_harness.models.json_types import JsonTypes
from tests.harness.ticket_tree.fixer_files.helpers import (
    BASE_SERVICE,
    HELD_BY_OTHER,
    OLD_SUB_FOLDER_FILE,
    other_ticket_holds,
    own_paths,
    plan_files,
    planned_repo,
    write,
)
from tests.harness.ticket_tree.helpers import (
    OTHER,
    TICKET,
    TICKET_FOLDER,
    add_worktree,
    git,
    repo_root,
    run,
    run_json,
)

README = "backend/svc/README.md"
GRAPH = ["backend/svc/.graphify/graph.svg"]
LANGUAGE_GUARD = "tests/extension/pack/test_language_name.py"
CONVENTION = "tests/convention/scanner/style/em_dash.py"
ORDINARY = "tests/core/plain/test_plain.py"
NOT_IN_REPOSITORY = "tests/convention/fixtures/builtin-generics/src/demo/pkg/generic.py.txt"
MKDOCS = "mkdocs.yml"
WORKER_TREE = ".claude/worktrees/wf_6c3cddeb-d77-54"
FRESH = "backend/svc/src/erp_svc/other/fresh.py"
TEST_HELPER = "tests/harness/layout/moves/conftest.py"
DOCUMENTS = ["PLAN.md", "TICKET.md", "PROGRESS.md", "REVIEW.md", "EXPLAIN.md", "IMPLEMENTATION.md"]
FAILING_TEST = "tests/layout/manual/help/test_coverage.py"
FAILING_HELPER = "tests/layout/manual/help/helpers.py"
FAILING_SOURCE = "backend/svc/src/erp_svc/orphan/orphan.py"
TEST_FIX = f"FIX-{FAILING_TEST}"
SOURCE_FIX = f"FIX-{FAILING_SOURCE}"


def readme_repo(tmp_path: Path) -> Path:
    main = planned_repo(tmp_path)
    write(main, {README: "# svc\n"})
    git(main, "add", "--", README)
    git(main, "commit", "-q", "-m", "readme")
    return main


def guard_repo(tmp_path: Path) -> Path:
    main = planned_repo(tmp_path)
    guard = (repo_root() / LANGUAGE_GUARD).read_text(encoding="utf-8")
    ordinary = (
        "from pathlib import Path\n\n\ndef test_a(tmp_path: Path) -> None:\n    assert not list(tmp_path.rglob('*'))\n"
    )
    write(main, {LANGUAGE_GUARD: guard, CONVENTION: "class EmDash:\n    pass\n", ORDINARY: ordinary})
    git(main, "add", "--", LANGUAGE_GUARD, CONVENTION, ORDINARY)
    git(main, "commit", "-q", "-m", "tests")
    return main


def mkdocs_repo(tmp_path: Path) -> Path:
    main = planned_repo(tmp_path)
    write(main, {MKDOCS: "site_name: demo\n"})
    git(main, "add", "--", MKDOCS)
    git(main, "commit", "-q", "-m", "mkdocs")
    return main


def develop_changes(main: Path, files: Dict[str, str]) -> None:
    """Commit ``files`` on ``origin/develop`` after the shared branch's base, as a pull request merged there does."""
    side = add_worktree(main, "develop-side")
    write(side, files)
    git(side, "add", "-A")
    git(side, "commit", "-q", "-m", "merged on develop")
    git(main, "update-ref", "refs/remotes/origin/develop", git(side, "rev-parse", "HEAD").strip())
    git(main, "worktree", "remove", "--force", str(side))


def refused_flags(result: JsonTypes.Object, flag: str) -> List[List[str]]:
    refused = result["refused"]
    assert isinstance(refused, list)
    return [
        [str(entry["file"]), str(entry["reason"])] for entry in refused if isinstance(entry, dict) and entry.get(flag)
    ]


def refused_guards(result: JsonTypes.Object) -> List[List[str]]:
    refused = result["refused"]
    assert isinstance(refused, list)
    return [
        [str(entry["file"]), str(entry["reason"])] for entry in refused if isinstance(entry, dict) and entry["guard"]
    ]


def adopt(main: Path, task: str, *paths: str) -> JsonTypes.Object:
    arguments = [argument for path in paths for argument in ("--path", path)]
    return run_json(main, "adopt", "--task", task, *arguments)


def refused_owners(result: JsonTypes.Object) -> List[List[str]]:
    refused = result["refused"]
    assert isinstance(refused, list)
    return [[str(entry["file"]), str(entry["owner"])] for entry in refused if isinstance(entry, dict)]


class TestTicketTreeAdopt:
    def test_a_file_no_task_owns_is_given_to_the_task_in_the_plan_with_an_event(self, tmp_path: Path) -> None:
        main = readme_repo(tmp_path)
        result = adopt(main, "K02", README)
        assert result["adopted"] == [{"task": "K02", "file": name} for name in [README]]
        assert result["refused"] == []
        assert README in plan_files(main, "K02")
        progress = (main / TICKET_FOLDER / "PROGRESS.md").read_text(encoding="utf-8")
        assert f"No task owned {README}: given to K02" in progress

    def test_an_adopted_change_and_deletion_become_the_ticket_s_own_files(self, tmp_path: Path) -> None:
        main = readme_repo(tmp_path)
        write(main, {README: "# svc, changed by the coordinator\n"})
        (main / OLD_SUB_FOLDER_FILE).unlink()
        assert README not in own_paths(main)
        result = adopt(main, "K02", README, OLD_SUB_FOLDER_FILE)
        assert {"task": "K02", "file": OLD_SUB_FOLDER_FILE} in result["adopted"]
        assert {README, OLD_SUB_FOLDER_FILE} <= set(own_paths(main))
        assert result["tracked"] == [README, OLD_SUB_FOLDER_FILE]
        assert not set(GRAPH) & set(own_paths(main))
        changed = CheckRepository().changed_files("develop", TICKET, main)
        assert README in changed
        assert OLD_SUB_FOLDER_FILE in changed

    def test_run_again_it_gives_nothing_twice(self, tmp_path: Path) -> None:
        main = readme_repo(tmp_path)
        adopt(main, "K02", README)
        assert adopt(main, "K02", README)["adopted"] == []
        assert plan_files(main, "K02").count(README) == 1

    def test_a_file_another_task_owns_is_refused_with_its_owner(self, tmp_path: Path) -> None:
        main = readme_repo(tmp_path)
        result = adopt(main, "K02", BASE_SERVICE)
        assert result["adopted"] == []
        assert refused_owners(result) == [[BASE_SERVICE, "K01"]]
        assert BASE_SERVICE not in plan_files(main, "K02")

    def test_a_file_another_open_ticket_holds_is_refused_with_that_ticket(self, tmp_path: Path) -> None:
        main = readme_repo(tmp_path)
        other_ticket_holds(main, HELD_BY_OTHER)
        result = adopt(main, "K02", HELD_BY_OTHER)
        assert refused_owners(result) == [[HELD_BY_OTHER, OTHER]]

    @pytest.mark.parametrize("task", ["K09", "FIX-K02+K09", f"FIX-FIX-{FAILING_TEST}+K02", "FIX-"])
    def test_a_task_the_plan_does_not_know_gets_nothing(self, tmp_path: Path, task: str) -> None:
        main = readme_repo(tmp_path)
        result = adopt(main, task, README)
        assert result["adopted"] == []
        assert refused_owners(result) == [[README, ""]]
        assert README not in own_paths(main)

    def test_a_fix_task_of_several_tasks_gives_the_file_to_the_first(self, tmp_path: Path) -> None:
        main = readme_repo(tmp_path)
        adopted = adopt(main, "FIX-K01+K02", README)["adopted"]
        assert adopted == [{"task": "K01", "file": name} for name in [README]]

    def test_a_ticket_with_no_plan_gives_nothing(self, tmp_path: Path) -> None:
        main = readme_repo(tmp_path)
        result = run(main, "adopt", "--task", "K02", "--path", README, ticket="T9.77")
        assert '"adopted": []' in result.stdout
        assert README not in plan_files(main, "K02")

    def test_a_test_that_walks_the_whole_source_tree_is_never_given(self, tmp_path: Path) -> None:
        main = guard_repo(tmp_path)
        result = adopt(main, "K02", LANGUAGE_GUARD)
        assert result["adopted"] == []
        guards = refused_guards(result)
        assert [name for name, _ in guards] == [LANGUAGE_GUARD]
        assert guards[0][1].startswith("a guard test that walks the whole source tree, which no task of the plan owns")
        assert "never an exemption" in guards[0][1]
        assert LANGUAGE_GUARD not in plan_files(main, "K02")

    def test_a_convention_test_is_never_given(self, tmp_path: Path) -> None:
        main = guard_repo(tmp_path)
        result = adopt(main, "K02", CONVENTION)
        assert result["adopted"] == []
        assert [name for name, _ in refused_guards(result)] == [CONVENTION]
        assert CONVENTION not in plan_files(main, "K02")

    def test_an_ordinary_test_file_is_still_given(self, tmp_path: Path) -> None:
        main = guard_repo(tmp_path)
        result = adopt(main, "K02", ORDINARY, LANGUAGE_GUARD)
        assert result["adopted"] == [{"task": "K02", "file": ORDINARY}]
        assert [name for name, _ in refused_guards(result)] == [LANGUAGE_GUARD]
        assert ORDINARY in plan_files(main, "K02")

    def test_a_path_in_no_file_of_the_repository_is_never_a_guard_test(self, tmp_path: Path) -> None:
        main = guard_repo(tmp_path)
        result = adopt(main, "K02", NOT_IN_REPOSITORY)
        assert refused_guards(result) == []
        assert result["absent"] == []

    def test_with_present_only_a_path_in_no_file_of_the_repository_is_absent_and_never_given(
        self, tmp_path: Path
    ) -> None:
        main = guard_repo(tmp_path)
        arguments = ["--path", NOT_IN_REPOSITORY, "--path", CONVENTION, "--present-only"]
        result = run_json(main, "adopt", "--task", "K02", *arguments)
        assert result["absent"] == [NOT_IN_REPOSITORY]
        assert result["adopted"] == []
        assert [name for name, _ in refused_guards(result)] == [CONVENTION]
        assert NOT_IN_REPOSITORY not in plan_files(main, "K02")

    def test_a_convention_test_deleted_in_the_home_is_still_a_guard(self, tmp_path: Path) -> None:
        main = guard_repo(tmp_path)
        (main / CONVENTION).unlink()
        result = adopt(main, "K02", CONVENTION)
        assert result["adopted"] == []
        assert [name for name, _ in refused_guards(result)] == [CONVENTION]

    def test_an_absolute_path_in_a_worker_worktree_is_given_as_its_repository_path(self, tmp_path: Path) -> None:
        main = mkdocs_repo(tmp_path)
        result = adopt(main, "K02", f"{main}/{WORKER_TREE}/{MKDOCS}")
        assert result["adopted"] == [{"task": "K02", "file": MKDOCS}]
        assert result["refused"] == []
        assert MKDOCS in plan_files(main, "K02")
        assert not [name for name in plan_files(main, "K02") if ".claude/worktrees" in name]
        assert MKDOCS in own_paths(main)

    def test_a_relative_path_in_a_worker_worktree_is_given_without_its_prefix(self, tmp_path: Path) -> None:
        main = mkdocs_repo(tmp_path)
        result = adopt(main, "K02", f"{WORKER_TREE}/{MKDOCS}", f"{main}/{MKDOCS}")
        assert result["adopted"] == [{"task": "K02", "file": MKDOCS}]
        assert plan_files(main, "K02").count(MKDOCS) == 1
        assert not [name for name in plan_files(main, "K02") if ".claude/worktrees" in name]

    def test_a_path_in_a_worker_worktree_is_recorded_in_the_state_by_its_repository_path(self, tmp_path: Path) -> None:
        main = mkdocs_repo(tmp_path)
        copy = main / WORKER_TREE / MKDOCS
        copy.parent.mkdir(parents=True)
        copy.write_text("site_name: demo\n", encoding="utf-8")
        adopt(main, "K02", f"{WORKER_TREE}/{MKDOCS}", f"{main}/{WORKER_TREE}/{MKDOCS}")
        assert own_paths(main).count(MKDOCS) == 1
        assert not [name for name in own_paths(main) if ".claude/worktrees" in name]

    def test_a_path_outside_the_repository_is_refused_and_never_given(self, tmp_path: Path) -> None:
        main = mkdocs_repo(tmp_path)
        elsewhere = str(tmp_path / "elsewhere" / MKDOCS)
        result = adopt(main, "K02", elsewhere, f"../elsewhere/{MKDOCS}", WORKER_TREE)
        assert result["adopted"] == []
        assert sorted(refused_owners(result)) == sorted(
            [[elsewhere, ""], [f"../elsewhere/{MKDOCS}", ""], [WORKER_TREE, ""]]
        )
        refused = result["refused"]
        assert isinstance(refused, list)
        assert all(isinstance(entry, dict) and "outside the repository" in str(entry["reason"]) for entry in refused)
        assert MKDOCS not in plan_files(main, "K02")
        assert not [name for name in plan_files(main, "K02") if "elsewhere" in name or ".claude/worktrees" in name]

    def test_an_absolute_path_in_a_worker_worktree_of_another_checkout_is_given_as_its_repository_path(
        self, tmp_path: Path
    ) -> None:
        main = mkdocs_repo(tmp_path)
        other = tmp_path / "other-checkout" / ".claude" / "worktrees" / "wf_cdc65427-b9e-12"
        result = adopt(main, "K02", f"{other}/{MKDOCS}", f"{tmp_path / 'other-checkout' / WORKER_TREE}")
        assert result["adopted"] == [{"task": "K02", "file": MKDOCS}]
        assert refused_owners(result) == [[f"{tmp_path / 'other-checkout' / WORKER_TREE}", ""]]
        assert not [name for name in plan_files(main, "K02") if ".claude/worktrees" in name]

    @pytest.mark.parametrize("document", DOCUMENTS)
    def test_a_document_of_the_ticket_is_never_given_to_a_task(self, tmp_path: Path, document: str) -> None:
        main = readme_repo(tmp_path)
        name = f"{TICKET_FOLDER}/{document}"
        plan_before = (main / TICKET_FOLDER / "PLAN.md").read_text(encoding="utf-8")
        result = adopt(main, "K02", name)
        assert result["adopted"] == []
        refused = result["refused"]
        assert isinstance(refused, list)
        assert [[entry["file"], entry["owner"], entry["document"]] for entry in refused] == [[name, "", True]]
        reason = str(refused[0]["reason"])
        assert reason.startswith(f"{document}, a document of the ticket {TICKET} that no task of the plan lists")
        assert "a plan change the person approves (TKT-3, TKT-11)" in reason
        assert name not in plan_files(main, "K02")
        assert (main / TICKET_FOLDER / "PLAN.md").read_text(encoding="utf-8") == plan_before

    def test_a_file_beside_the_documents_of_the_ticket_is_no_document(self, tmp_path: Path) -> None:
        main = readme_repo(tmp_path)
        name = f"{TICKET_FOLDER}/tests-evidences/PLAN.md"
        result = adopt(main, "K02", name)
        assert result["adopted"] == [{"task": "K02", "file": name}]
        assert result["refused"] == []

    def test_a_file_develop_changed_after_the_shared_branch_s_base_is_refused_for_a_refresh(
        self, tmp_path: Path
    ) -> None:
        main = readme_repo(tmp_path)
        develop_changes(main, {OLD_SUB_FOLDER_FILE: "OLD = 2\n"})
        result = adopt(main, "K02", OLD_SUB_FOLDER_FILE)
        assert result["adopted"] == []
        behind = refused_flags(result, "behind")
        assert [name for name, _ in behind] == [OLD_SUB_FOLDER_FILE]
        assert "origin/develop changed it after the base of the shared branch" in behind[0][1]
        assert f"ticket_tree.py refresh --ticket {TICKET}" in behind[0][1]
        assert refused_owners(result) == [[OLD_SUB_FOLDER_FILE, ""]]
        assert OLD_SUB_FOLDER_FILE not in plan_files(main, "K02")

    def test_a_file_new_on_develop_is_refused_for_a_refresh_and_never_absent(self, tmp_path: Path) -> None:
        main = readme_repo(tmp_path)
        develop_changes(main, {FRESH: "FRESH = 1\n"})
        result = run_json(main, "adopt", "--task", "K02", "--path", FRESH, "--present-only")
        assert result["absent"] == []
        assert [name for name, _ in refused_flags(result, "behind")] == [FRESH]
        assert FRESH not in plan_files(main, "K02")

    def test_a_file_develop_left_as_the_base_has_it_is_still_given(self, tmp_path: Path) -> None:
        main = readme_repo(tmp_path)
        develop_changes(main, {"a.txt": "changed on develop\n"})
        result = adopt(main, "K02", OLD_SUB_FOLDER_FILE)
        assert result["adopted"] == [{"task": "K02", "file": OLD_SUB_FOLDER_FILE}]
        assert refused_flags(result, "behind") == []

    def test_a_test_writer_is_never_given_a_file_that_is_no_test(self, tmp_path: Path) -> None:
        main = readme_repo(tmp_path)
        result = adopt(main, "K03", OLD_SUB_FOLDER_FILE)
        assert result["adopted"] == []
        tests_only = refused_flags(result, "tests_only")
        assert [name for name, _ in tests_only] == [OLD_SUB_FOLDER_FILE]
        assert "K03 is a test-writer, which writes tests only" in tests_only[0][1]
        assert "K01, K02, whose folder holds it" in tests_only[0][1]
        assert refused_owners(result) == [[OLD_SUB_FOLDER_FILE, ""]]
        assert OLD_SUB_FOLDER_FILE not in plan_files(main, "K03")

    def test_a_test_writer_is_never_given_a_readme_and_no_task_s_folder_holds_it(self, tmp_path: Path) -> None:
        main = readme_repo(tmp_path)
        result = adopt(main, "K03", README)
        assert result["adopted"] == []
        tests_only = refused_flags(result, "tests_only")
        assert [name for name, _ in tests_only] == [README]
        assert "an implementer or a doc-writer task" in tests_only[0][1]

    def test_a_test_writer_is_still_given_a_test_file(self, tmp_path: Path) -> None:
        main = readme_repo(tmp_path)
        result = adopt(main, "K03", TEST_HELPER)
        assert result["adopted"] == [{"task": "K03", "file": TEST_HELPER}]
        assert result["refused"] == []

    def test_a_fix_task_of_a_test_writer_and_a_coding_task_gives_a_file_that_is_no_test_to_the_coding_task(
        self, tmp_path: Path
    ) -> None:
        main = readme_repo(tmp_path)
        result = adopt(main, "FIX-K03+K02", OLD_SUB_FOLDER_FILE)
        assert result["adopted"] == [{"task": "K02", "file": OLD_SUB_FOLDER_FILE}]
        assert OLD_SUB_FOLDER_FILE in plan_files(main, "K02")

    def test_a_fix_task_of_a_failing_file_no_task_owns_is_given_a_file_no_task_owns_as_the_ticket_s_own(
        self, tmp_path: Path
    ) -> None:
        main = readme_repo(tmp_path)
        plan_before = (main / TICKET_FOLDER / "PLAN.md").read_text(encoding="utf-8")
        write(main, {README: "# svc, with the new command\n"})
        result = adopt(main, SOURCE_FIX, README)
        assert result["adopted"] == [{"task": SOURCE_FIX, "file": README}]
        assert result["refused"] == []
        assert result["tracked"] == [README]
        assert README in own_paths(main)
        assert README in CheckRepository().changed_files("develop", TICKET, main)
        assert (main / TICKET_FOLDER / "PLAN.md").read_text(encoding="utf-8") == plan_before

    def test_a_test_fix_task_of_a_failing_test_no_task_owns_is_given_a_test_file(self, tmp_path: Path) -> None:
        main = readme_repo(tmp_path)
        write(main, {FAILING_TEST: "def test_a() -> None:\n    pass\n", FAILING_HELPER: "NAMES = []\n"})
        git(main, "add", "--", FAILING_TEST, FAILING_HELPER)
        git(main, "commit", "-q", "-m", "manual tests")
        result = adopt(main, TEST_FIX, FAILING_HELPER, FAILING_TEST)
        assert result["adopted"] == [{"task": TEST_FIX, "file": FAILING_HELPER}]
        assert result["refused"] == []
        assert FAILING_HELPER in own_paths(main)

    def test_a_fix_task_of_a_failing_file_gives_nothing_twice(self, tmp_path: Path) -> None:
        main = readme_repo(tmp_path)
        assert adopt(main, SOURCE_FIX, README)["adopted"] == [{"task": SOURCE_FIX, "file": README}]
        again = adopt(main, SOURCE_FIX, README)
        assert again["adopted"] == []
        assert again["refused"] == []
        assert own_paths(main).count(README) == 1

    def test_a_test_fix_task_of_a_failing_test_is_never_given_a_file_that_is_no_test(self, tmp_path: Path) -> None:
        main = readme_repo(tmp_path)
        result = adopt(main, TEST_FIX, README)
        assert result["adopted"] == []
        tests_only = refused_flags(result, "tests_only")
        assert [name for name, _ in tests_only] == [README]
        assert f"{TEST_FIX} is a test-writer, which writes tests only" in tests_only[0][1]
        assert README not in own_paths(main)

    def test_a_fix_task_of_a_failing_file_is_refused_another_task_s_file_a_document_and_a_path_outside(
        self, tmp_path: Path
    ) -> None:
        main = readme_repo(tmp_path)
        plan = f"{TICKET_FOLDER}/PLAN.md"
        elsewhere = str(tmp_path / "elsewhere" / MKDOCS)
        result = adopt(main, SOURCE_FIX, BASE_SERVICE, plan, elsewhere)
        assert result["adopted"] == []
        assert sorted(refused_owners(result)) == sorted([[BASE_SERVICE, "K01"], [plan, ""], [elsewhere, ""]])
        assert [name for name, _ in refused_flags(result, "document")] == [plan]
        assert BASE_SERVICE not in own_paths(main)

    def test_a_fix_task_of_a_failing_file_is_never_given_a_guard_test(self, tmp_path: Path) -> None:
        main = guard_repo(tmp_path)
        result = adopt(main, SOURCE_FIX, LANGUAGE_GUARD, ORDINARY)
        assert result["adopted"] == [{"task": SOURCE_FIX, "file": ORDINARY}]
        guards = refused_guards(result)
        assert [name for name, _ in guards] == [LANGUAGE_GUARD]
        assert guards[0][1].startswith("a guard test that walks the whole source tree, which no task of the plan owns")
        assert LANGUAGE_GUARD not in own_paths(main)

    def test_a_fix_task_of_a_failing_file_is_never_given_a_file_develop_changed(self, tmp_path: Path) -> None:
        main = readme_repo(tmp_path)
        develop_changes(main, {OLD_SUB_FOLDER_FILE: "OLD = 2\n"})
        result = adopt(main, SOURCE_FIX, OLD_SUB_FOLDER_FILE)
        assert result["adopted"] == []
        assert [name for name, _ in refused_flags(result, "behind")] == [OLD_SUB_FOLDER_FILE]
        assert OLD_SUB_FOLDER_FILE not in own_paths(main)

    def test_a_fix_task_of_a_failing_file_is_never_given_a_file_another_open_ticket_holds(self, tmp_path: Path) -> None:
        main = readme_repo(tmp_path)
        other_ticket_holds(main, HELD_BY_OTHER)
        result = adopt(main, SOURCE_FIX, HELD_BY_OTHER)
        assert result["adopted"] == []
        assert refused_owners(result) == [[HELD_BY_OTHER, OTHER]]
