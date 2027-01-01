from __future__ import annotations

import io
import json
import re
from pathlib import Path

import pytest

from hscaffold.model.module.ticket.done.enums import DoneStatus
from hscaffold.module.ticket.done.check.check import DoneCheck
from hscaffold.module.ticket.flow import TicketFlow
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from tests.module.ticket.done.check.helpers import (
    PLANTED,
    TICKET_ID,
    a_done_check,
    git,
    run_check,
    state,
    worktrees,
    write,
)
from tests.module.ticket.done.check.reuse.helpers import (
    PACK_CHECKS,
    TICKET_FOLDER,
    a_clean_project,
    evidence_folder,
    mark_evidence,
    rewritten,
    verdict_file,
)

DOCUMENTS = "documents"
NONE_RAN = dict.fromkeys(PACK_CHECKS, False)
ALL_RAN = dict.fromkeys(PACK_CHECKS, True)


def start_commit(root: Path) -> str:
    return git(root, "merge-base", "HEAD", "origin/develop").strip()


class TestDoneCheckReuse:
    def test_a_second_check_on_unchanged_code_reuses_the_verdict(self, tmp_path: Path) -> None:
        root = a_clean_project(tmp_path)
        first = run_check(a_done_check(root))

        second = run_check(a_done_check(root))

        assert not first.reused
        assert second.reused
        assert second.passed
        assert [(verdict.name, verdict.status) for verdict in second.verdicts] == [
            (verdict.name, verdict.status) for verdict in first.verdicts
        ]

    def test_a_reused_verdict_runs_no_check_and_keeps_each_evidence_file(self, tmp_path: Path) -> None:
        root = a_clean_project(tmp_path)
        run_check(a_done_check(root))
        marked = mark_evidence(root)

        report = run_check(a_done_check(root))

        assert report.reused
        assert rewritten(marked) == NONE_RAN

    def test_a_reused_verdict_writes_the_same_record_again(self, tmp_path: Path) -> None:
        root = a_clean_project(tmp_path)
        run_check(a_done_check(root))
        file = verdict_file(root)
        first = file.read()
        compact = json.dumps(json.loads(file.path.read_text(encoding="utf-8")))
        file.path.write_text(compact, encoding="utf-8")

        run_check(a_done_check(root))

        second = file.read()
        assert file.path.read_text(encoding="utf-8") != compact
        assert second.passed
        assert second.checks == first.checks
        assert (second.code, second.files, second.base_commit) == (first.code, first.files, first.base_commit)
        assert second.suite == first.suite
        assert second.run != first.run
        assert second.reuse is not None
        assert (second.reuse.run, second.reuse.merge_commit) == (first.run, start_commit(root))

    def test_a_reused_verdict_has_its_own_event_in_the_progress(self, tmp_path: Path) -> None:
        root = a_clean_project(tmp_path)
        run_check(a_done_check(root))
        first = verdict_file(root).read()

        run_check(a_done_check(root))

        events = TicketProgressFile(TicketFlow(root).folder(TICKET_ID)).events()
        assert events == [
            DoneCheck.EVENT.format(passed=5, failed=0, skipped=0),
            DoneCheck.REUSED_EVENT.format(passed=5, failed=0, skipped=0)
            + DoneCheck.REUSE_SOURCE.format(run=first.run, commit=start_commit(root)),
        ]

    def test_the_output_says_that_the_verdict_was_reused(self, tmp_path: Path) -> None:
        root = a_clean_project(tmp_path)
        first_output, second_output = io.StringIO(), io.StringIO()
        run_check(a_done_check(root, first_output))

        run_check(a_done_check(root, second_output))

        assert "reused" not in first_output.getvalue()
        assert "reused" in second_output.getvalue()

    @pytest.mark.parametrize(
        ("name", "text"),
        [("src/feature.py", "x = 2\n"), ("src/feature.py", "x = 1\r\n"), ("tests/test_feature.py", "\n")],
    )
    def test_one_changed_byte_of_an_own_file_runs_every_check_again(self, tmp_path: Path, name: str, text: str) -> None:
        root = a_clean_project(tmp_path)
        run_check(a_done_check(root))
        marked = mark_evidence(root)
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_bytes(text.encode("utf-8"))

        report = run_check(a_done_check(root))

        assert not report.reused
        assert rewritten(marked) == ALL_RAN

    def test_a_development_branch_that_moved_the_start_commit_runs_every_check_again(self, tmp_path: Path) -> None:
        root = a_clean_project(tmp_path)
        run_check(a_done_check(root))
        marked = mark_evidence(root)
        write(root, "docs/page.md", "# A page\n")
        git(root, "add", "docs/page.md")
        git(root, "commit", "-q", "-m", "Add a page")
        git(root, "push", "-q", "origin", "HEAD:develop")

        report = run_check(a_done_check(root))

        assert not report.reused
        assert rewritten(marked) == ALL_RAN

    def test_a_failed_run_is_never_reused(self, tmp_path: Path) -> None:
        root = a_clean_project(tmp_path, PLANTED)
        run_check(a_done_check(root))
        marked = mark_evidence(root)

        report = run_check(a_done_check(root))

        assert not report.reused
        assert not report.passed
        assert rewritten(marked) == ALL_RAN

    def test_a_change_below_the_ticket_folder_only_keeps_the_reuse(self, tmp_path: Path) -> None:
        root = a_clean_project(tmp_path)
        run_check(a_done_check(root))
        marked = mark_evidence(root)
        write(root, f"{TICKET_FOLDER}/notes.md", "# Notes\n")

        report = run_check(a_done_check(root))

        assert report.reused
        assert rewritten(marked) == NONE_RAN

    @pytest.mark.parametrize("document", ["REVIEW.md", "EXPLAIN.md", "IMPLEMENTATION.md"])
    def test_a_broken_link_in_a_document_fails_the_reused_report(self, tmp_path: Path, document: str) -> None:
        root = a_clean_project(tmp_path)
        run_check(a_done_check(root))
        marked = mark_evidence(root)
        write(root, f"{TICKET_FOLDER}/{document}", "[missing](missing.md)\n")

        report = run_check(a_done_check(root))

        assert report.reused
        assert not report.passed
        assert (report.verdicts[-1].name, report.verdicts[-1].status) == (DOCUMENTS, DoneStatus.FAILED)
        assert rewritten(marked) == NONE_RAN
        assert not verdict_file(root).read().passed

    def test_the_documents_check_of_the_last_record_is_replaced_and_not_repeated(self, tmp_path: Path) -> None:
        root = a_clean_project(tmp_path)
        write(root, f"{TICKET_FOLDER}/EXPLAIN.md", "[code](../../../src/feature.py)\n")
        first = run_check(a_done_check(root))
        write(root, f"{TICKET_FOLDER}/EXPLAIN.md", "[missing](missing.md)\n")

        second = run_check(a_done_check(root))

        assert (first.verdicts[-1].name, first.verdicts[-1].status) == (DOCUMENTS, DoneStatus.PASSED)
        assert second.reused
        assert [verdict.name for verdict in second.verdicts] == [verdict.name for verdict in first.verdicts]
        assert second.verdicts[-1].status == DoneStatus.FAILED
        assert [check.name for check in verdict_file(root).read().checks] == [
            verdict.name for verdict in second.verdicts
        ]

    def test_without_the_three_documents_no_documents_verdict_is_added(self, tmp_path: Path) -> None:
        root = a_clean_project(tmp_path)
        first = run_check(a_done_check(root))

        second = run_check(a_done_check(root))

        assert second.reused
        assert DOCUMENTS not in [verdict.name for verdict in [*first.verdicts, *second.verdicts]]

    def test_the_code_files_leave_out_the_ticket_folder(self, tmp_path: Path) -> None:
        root = a_clean_project(tmp_path)
        own = [
            f"{TICKET_FOLDER}/",
            "src/feature.py",
            f"{TICKET_FOLDER}/notes.md",
            "docs/tickets/T1.02/notes.md",
            "tests/test_feature.py",
        ]

        files = a_done_check(root).code_files(TICKET_ID, own)

        assert files == ["src/feature.py", "docs/tickets/T1.02/notes.md", "tests/test_feature.py"]

    def test_the_record_of_a_full_run_holds_the_code_it_judged(self, tmp_path: Path) -> None:
        root = a_clean_project(tmp_path)

        run_check(a_done_check(root))

        record = verdict_file(root).read()
        assert record.code is not None
        assert re.fullmatch(r"[0-9a-f]{64}", record.code)
        assert record.files == ["src/feature.py", "tests/test_feature.py"]
        assert record.base_commit == start_commit(root)
        assert record.suite is not None
        assert re.fullmatch(r"[0-9a-f]{64}", record.suite)
        assert record.run is not None
        assert re.fullmatch(r"\d{8}T\d{12}Z", record.run)
        assert record.reuse is None

    @pytest.mark.parametrize("content", [b"not json", b"{}", b"\xff\xfe"])
    def test_an_unreadable_verdict_file_is_not_reused_and_every_check_runs(
        self, tmp_path: Path, content: bytes
    ) -> None:
        root = a_clean_project(tmp_path)
        run_check(a_done_check(root))
        marked = mark_evidence(root)
        verdict_file(root).path.write_bytes(content)

        report = run_check(a_done_check(root))

        assert not report.reused
        assert report.passed
        assert rewritten(marked) == ALL_RAN
        assert verdict_file(root).read().passed

    def test_a_reused_verdict_leaves_the_checkout_unchanged(self, tmp_path: Path) -> None:
        root = a_clean_project(tmp_path)
        run_check(a_done_check(root))
        before = state(root)
        folder = sorted(path.name for path in evidence_folder(root).iterdir())

        report = run_check(a_done_check(root))

        assert report.reused
        assert state(root) == before
        assert worktrees(root) == [root]
        assert sorted(path.name for path in evidence_folder(root).iterdir()) == folder
