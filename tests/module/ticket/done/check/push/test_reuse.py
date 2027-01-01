from __future__ import annotations

from pathlib import Path
from typing import List

from hscaffold.model.module.ticket.done.enums import DoneStatus
from hscaffold.model.module.ticket.done.report.report import DoneReport
from hscaffold.module.ticket.done.check.check import DoneCheck
from tests.module.ticket.done.check.helpers import TICKET_ID, state, write
from tests.module.ticket.done.check.push.helpers import (
    FAILING_SUITE,
    SUITE_FILE,
    a_covered_project,
    commit_on_develop,
    last_event,
    move_base,
    run_full,
    run_push,
)
from tests.module.ticket.done.check.reuse.helpers import (
    MARKER,
    TICKET_FOLDER,
    mark_evidence,
    rewritten,
    verdict_file,
)

CONVENTION = "python-convention"
INSTALL_ONLY = {"python-install": True, "python-lint": False, "python-typecheck": False, "python-test": False}


def names(report: DoneReport) -> List[str]:
    return [verdict.name for verdict in report.verdicts]


def status(report: DoneReport, name: str) -> DoneStatus:
    return next(verdict.status for verdict in report.verdicts if verdict.name == name)


class TestDoneCheckPushReuse:
    def test_a_moved_base_branch_runs_no_check_of_the_whole_suite_again(self, tmp_path: Path) -> None:
        root = a_covered_project(tmp_path)
        first = run_full(root)
        marked = mark_evidence(root)
        merge_evidence = next(
            check.output for check in verdict_file(root).read().checks if check.name == DoneCheck.MERGE_CHECK
        )
        (root / str(merge_evidence)).write_text(MARKER, encoding="utf-8")
        move_base(tmp_path, root)

        report = run_push(root)

        assert report.reused
        assert report.passed
        assert rewritten(marked) == INSTALL_ONLY
        assert (root / str(merge_evidence)).read_text(encoding="utf-8") != MARKER
        assert status(report, DoneCheck.MERGE_CHECK) == DoneStatus.PASSED
        assert status(report, CONVENTION) == DoneStatus.PASSED
        assert [name for name in names(report) if name in names(first)] == names(first)
        assert [check.name for check in verdict_file(root).read().checks] == names(report)

    def test_a_conflicting_change_on_the_base_branch_fails_on_each_file(self, tmp_path: Path) -> None:
        root = a_covered_project(tmp_path)
        write(root, "tests/test_feature.py", "\n")
        run_full(root)
        commit_on_develop(tmp_path, {"src/feature.py": "x = 3\n", "tests/test_feature.py": "y = 1\n"})
        before = state(root)

        report = run_push(root)

        assert not report.passed
        assert not report.reused
        merge = next(verdict for verdict in report.verdicts if verdict.name == DoneCheck.MERGE_CHECK)
        assert merge.status == DoneStatus.FAILED
        assert [failure.file for failure in merge.failures] == ["src/feature.py", "tests/test_feature.py"]
        assert not verdict_file(root).read().passed
        assert state(root) == before

    def test_a_broken_link_in_a_document_fails_the_documents_check_and_is_named(self, tmp_path: Path) -> None:
        root = a_covered_project(tmp_path)
        run_full(root)
        move_base(tmp_path, root)
        write(root, f"{TICKET_FOLDER}/EXPLAIN.md", "[missing](missing.md)\n")

        report = run_push(root)

        assert report.reused
        assert not report.passed
        documents = next(verdict for verdict in report.verdicts if verdict.name == "documents")
        assert documents.status == DoneStatus.FAILED
        assert [failure.file for failure in documents.failures] == [f"docs/tickets/{TICKET_ID}/EXPLAIN.md"]
        assert not verdict_file(root).read().passed

    def test_a_broken_convention_on_the_merged_tree_fails_the_report(self, tmp_path: Path) -> None:
        root = a_covered_project(tmp_path)
        run_full(root)
        marked = mark_evidence(root)
        move_base(tmp_path, root, {SUITE_FILE: FAILING_SUITE})
        before = state(root)

        report = run_push(root)

        assert report.reused
        assert not report.passed
        assert status(report, CONVENTION) == DoneStatus.FAILED
        assert rewritten(marked) == INSTALL_ONLY
        assert not verdict_file(root).read().passed
        assert state(root) == before

    def test_a_reused_verdict_says_from_which_run_and_onto_which_commit(self, tmp_path: Path) -> None:
        root = a_covered_project(tmp_path)
        run_full(root)
        first = verdict_file(root).read()
        commit = move_base(tmp_path, root)

        report = run_push(root)

        record = verdict_file(root).read()
        assert record.reuse is not None
        assert (record.reuse.run, record.reuse.merge_commit) == (first.run, commit)
        assert record.run != first.run
        assert (record.code, record.files, record.base_commit, record.suite) == (
            first.code,
            first.files,
            first.base_commit,
            first.suite,
        )
        passed = [verdict.status for verdict in report.verdicts].count(DoneStatus.PASSED)
        failed = [verdict.status for verdict in report.verdicts].count(DoneStatus.FAILED)
        skipped = [verdict.status for verdict in report.verdicts].count(DoneStatus.NOT_APPLICABLE)
        assert last_event(root) == DoneCheck.REUSED_EVENT.format(
            passed=passed, failed=failed, skipped=skipped
        ) + DoneCheck.REUSE_SOURCE.format(run=first.run, commit=commit)

    def test_a_second_push_run_still_names_the_first_full_run(self, tmp_path: Path) -> None:
        root = a_covered_project(tmp_path)
        run_full(root)
        first = verdict_file(root).read()
        move_base(tmp_path, root)
        run_push(root)
        commit = move_base(tmp_path, root, {"docs/other.md": "# Other\n"})

        report = run_push(root)

        record = verdict_file(root).read()
        assert report.reused
        assert record.reuse is not None
        assert (record.reuse.run, record.reuse.merge_commit) == (first.run, commit)
