from __future__ import annotations

import io
from pathlib import Path
from typing import Dict, List

import pytest

from hscaffold.model.module.ticket.done.enums import DoneStatus
from hscaffold.model.module.ticket.done.report.report import DoneReport
from hscaffold.model.module.ticket.done.verdict.verdict import DoneVerdict
from hscaffold.module.ticket.done.check.check import DoneCheck
from hscaffold.module.ticket.flow import TicketFlow
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from tests.module.ticket.done.check.helpers import (
    CLEAN,
    PLANTED,
    TICKET_ID,
    a_done_check,
    a_project,
    push_to_origin,
    run_check,
    state,
    worktrees,
    write,
)

PACK_CHECKS = ["python-install", "python-lint", "python-typecheck", "python-test"]


class TestDoneCheck:
    def _verdicts(self, report: DoneReport) -> Dict[str, DoneVerdict]:
        return {verdict.name: verdict for verdict in report.verdicts}

    def _evidence_names(self, root: Path) -> List[str]:
        folder = TicketFlow(root).folder(TICKET_ID) / DoneCheck.EVIDENCE_FOLDER
        return sorted(path.name for path in folder.iterdir()) if folder.is_dir() else []

    def _conflicting_project(self, tmp_path: Path) -> Path:
        root = a_project(tmp_path, files=["src/app.py", "README.md"])
        push_to_origin(tmp_path, {"src/app.py": "print('theirs')\n", "README.md": "# Theirs\n"})
        write(root, "src/app.py", "print('mine')\n")
        write(root, "README.md", "# Mine\n")
        return root

    def test_the_own_files_are_the_ticket_folder_then_the_files_of_the_plan_once_each(self, tmp_path: Path) -> None:
        root = a_project(tmp_path, files=["src/feature.py", "tests/test_feature.py"])

        files = a_done_check(root).own_files(TICKET_ID)

        assert files == [f"docs/tickets/{TICKET_ID}/", "src/feature.py", "tests/test_feature.py"]

    def test_a_valid_ticket_passes_with_the_merge_first_then_each_check_of_the_pack(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        write(root, "src/feature.py", CLEAN)

        report = run_check(a_done_check(root))

        assert report.passed
        assert [verdict.name for verdict in report.verdicts] == [DoneCheck.MERGE_CHECK, *PACK_CHECKS]
        assert all(verdict.status == DoneStatus.PASSED for verdict in report.verdicts)

    def test_a_valid_ticket_keeps_one_evidence_file_for_each_check(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        write(root, "src/feature.py", CLEAN)

        report = run_check(a_done_check(root))

        names = self._evidence_names(root)
        verdicts = self._verdicts(report)
        for check in PACK_CHECKS:
            assert verdicts[check].evidence is not None
            assert len([name for name in names if check in name]) == 1

    def test_a_planted_error_in_an_own_file_fails_the_lint_with_its_file_and_line(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        write(root, "src/feature.py", PLANTED)

        report = run_check(a_done_check(root))

        verdicts = self._verdicts(report)
        assert not report.passed
        assert verdicts["python-lint"].status == DoneStatus.FAILED
        assert [(failure.file, failure.line) for failure in verdicts["python-lint"].failures] == [("src/feature.py", 2)]

    def test_the_other_checks_still_have_their_verdicts_after_a_failure(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        write(root, "src/feature.py", PLANTED)

        report = run_check(a_done_check(root))

        verdicts = self._verdicts(report)
        assert [verdict.name for verdict in report.failed] == ["python-lint"]
        for check in ("python-install", "python-typecheck", "python-test"):
            assert verdicts[check].status == DoneStatus.PASSED

    def test_a_planted_error_in_another_tickets_uncommitted_file_is_not_seen(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        write(root, "src/feature.py", CLEAN)
        write(root, "src/other.py", PLANTED)

        report = run_check(a_done_check(root))

        assert report.passed

    def test_a_conflict_with_develop_gives_only_the_merge_verdict_naming_each_file(self, tmp_path: Path) -> None:
        root = self._conflicting_project(tmp_path)

        report = run_check(a_done_check(root))

        assert not report.passed
        assert [verdict.name for verdict in report.verdicts] == [DoneCheck.MERGE_CHECK]
        verdict = report.verdicts[0]
        assert verdict.status == DoneStatus.FAILED
        assert sorted(str(failure.file) for failure in verdict.failures) == ["README.md", "src/app.py"]

    def test_a_conflict_writes_no_pack_evidence(self, tmp_path: Path) -> None:
        root = self._conflicting_project(tmp_path)

        run_check(a_done_check(root))

        assert self._evidence_names(root) == []

    def test_without_a_remote_the_merge_is_not_applicable_and_the_checks_run(self, tmp_path: Path) -> None:
        root = a_project(tmp_path, remote=False)
        write(root, "src/feature.py", CLEAN)

        report = run_check(a_done_check(root))

        verdicts = self._verdicts(report)
        assert report.passed
        assert verdicts[DoneCheck.MERGE_CHECK].status == DoneStatus.NOT_APPLICABLE
        assert verdicts[DoneCheck.MERGE_CHECK].reason != ""
        assert [name for name in verdicts if name.startswith("python-")] == PACK_CHECKS

    def test_a_change_to_a_page_only_has_one_not_applicable_verdict_named_python(self, tmp_path: Path) -> None:
        root = a_project(tmp_path, files=["docs/page.md"])
        write(root, "docs/page.md", "# A page\n")

        report = run_check(a_done_check(root))

        verdicts = [verdict for verdict in report.verdicts if verdict.name.startswith("python")]
        assert report.passed
        assert [(verdict.name, verdict.status) for verdict in verdicts] == [("python", DoneStatus.NOT_APPLICABLE)]

    def test_the_own_files_given_are_used_instead_of_the_plans(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        write(root, "src/feature.py", PLANTED)
        write(root, "src/clean.py", CLEAN)

        report = run_check(a_done_check(root), own_files=["src/clean.py"])

        assert report.passed

    def test_a_planted_error_in_a_given_own_file_that_the_plan_does_not_list_fails(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        write(root, "src/feature.py", CLEAN)
        write(root, "src/extra.py", PLANTED)

        report = run_check(a_done_check(root), own_files=["src/extra.py"])

        assert not report.passed
        assert [(failure.file, failure.line) for verdict in report.failed for failure in verdict.failures] == [
            ("src/extra.py", 2)
        ]

    @pytest.mark.parametrize(
        ("text", "event"),
        [
            (CLEAN, "Done check: 5 passed, 0 failed, 0 not applicable"),
            (PLANTED, "Done check: 4 passed, 1 failed, 0 not applicable"),
        ],
    )
    def test_progress_gains_one_event_for_the_check(self, tmp_path: Path, text: str, event: str) -> None:
        root = a_project(tmp_path)
        write(root, "src/feature.py", text)

        run_check(a_done_check(root))

        assert TicketProgressFile(TicketFlow(root).folder(TICKET_ID)).events() == [event]

    def test_the_event_is_written_with_the_format_of_the_class(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        write(root, "src/feature.py", CLEAN)

        run_check(a_done_check(root))

        events = TicketProgressFile(TicketFlow(root).folder(TICKET_ID)).events()
        assert events == [DoneCheck.EVENT.format(passed=5, failed=0, skipped=0)]

    def test_the_output_names_each_check_and_its_verdict(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        write(root, "src/feature.py", CLEAN)
        stream = io.StringIO()
        check = a_done_check(root, stream)

        check.show(run_check(check))

        lines = stream.getvalue().splitlines()
        for name in [DoneCheck.MERGE_CHECK, *PACK_CHECKS]:
            assert any(name in line and DoneStatus.PASSED.value in line for line in lines)

    def test_the_output_names_the_file_and_line_of_a_failure(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        write(root, "src/feature.py", PLANTED)
        stream = io.StringIO()
        check = a_done_check(root, stream)

        check.show(run_check(check))

        lines = stream.getvalue().splitlines()
        assert any("python-lint" in line and DoneStatus.FAILED.value in line for line in lines)
        assert any(line.strip().startswith("src/feature.py:2 ") for line in lines)

    @pytest.mark.parametrize("scenario", ["pass", "failure", "conflict"])
    def test_no_tree_is_left_and_the_checkout_does_not_move(self, tmp_path: Path, scenario: str) -> None:
        if scenario == "conflict":
            root = self._conflicting_project(tmp_path)
        else:
            root = a_project(tmp_path)
            write(root, "src/feature.py", PLANTED if scenario == "failure" else CLEAN)
        before = state(root)

        run_check(a_done_check(root))

        assert worktrees(root) == [str(root)]
        assert state(root) == before
