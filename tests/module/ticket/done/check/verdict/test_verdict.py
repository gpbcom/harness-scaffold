from __future__ import annotations

from pathlib import Path
from typing import Dict

import pytest

from hscaffold.model.module.ticket.done.enums import DoneStatus
from hscaffold.model.module.ticket.verdict.check.check import VerdictCheck
from hscaffold.model.module.ticket.verdict.enums import CheckStatus
from hscaffold.module.ticket.done.check.check import DoneCheck
from hscaffold.module.ticket.flow import TicketFlow
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.verdict.verdict import VerdictFile
from tests.module.ticket.done.check.helpers import (
    CLEAN,
    PLANTED,
    TICKET_ID,
    a_done_check,
    a_project,
    push_to_origin,
    run_check,
    write,
)

EXPECTED = {DoneStatus.PASSED: CheckStatus.PASSED, DoneStatus.NOT_APPLICABLE: CheckStatus.SKIPPED}


class TestDoneCheckVerdictFile:
    def _file(self, root: Path) -> VerdictFile:
        return VerdictFile(root / ".git", TICKET_ID)

    def _checks(self, file: VerdictFile) -> Dict[str, VerdictCheck]:
        return {check.name: check for check in file.read().checks}

    def test_the_check_writes_the_verdict_file_in_the_run_folder(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        write(root, "src/feature.py", CLEAN)

        run_check(a_done_check(root))

        file = self._file(root)
        assert file.exists()
        assert file.path == root / ".git" / "hscaffold" / TICKET_ID / "verdict.json"

    @pytest.mark.parametrize("text", [CLEAN, PLANTED])
    def test_the_file_agrees_with_the_returned_report(self, tmp_path: Path, text: str) -> None:
        root = a_project(tmp_path)
        write(root, "src/feature.py", text)

        report = run_check(a_done_check(root))

        record = self._file(root).read()
        assert record.ticket == TICKET_ID
        assert record.passed == report.passed
        assert [check.name for check in record.checks] == [verdict.name for verdict in report.verdicts]
        for verdict, check in zip(report.verdicts, record.checks, strict=True):
            assert check.exit_code == verdict.exit_code
            assert [(failure.file, failure.line) for failure in check.failures] == [
                (failure.file, failure.line) for failure in verdict.failures
            ]
            if verdict.status in EXPECTED:
                assert check.status == EXPECTED[verdict.status]
            else:
                assert check.status in (CheckStatus.FAILED, CheckStatus.TIMED_OUT)

    def test_a_planted_error_is_a_failed_check_with_its_command_and_its_evidence_path(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        write(root, "src/feature.py", PLANTED)

        report = run_check(a_done_check(root))

        checks = self._checks(self._file(root))
        lint = checks["python-lint"]
        assert lint.status == CheckStatus.FAILED
        assert lint.command
        assert [(failure.file, failure.line) for failure in lint.failures] == [("src/feature.py", 2)]
        evidence = next(verdict.evidence for verdict in report.verdicts if verdict.name == "python-lint")
        folder = TicketFlow(root).folder(TICKET_ID).relative_to(root).as_posix()
        assert lint.output == f"{folder}/{DoneCheck.EVIDENCE_FOLDER}/{evidence}.txt"
        assert (root / str(lint.output)).is_file()

    def test_a_passing_run_has_every_check_passed_with_its_command(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        write(root, "src/feature.py", CLEAN)

        run_check(a_done_check(root))

        record = self._file(root).read()
        assert record.passed
        assert all(check.status == CheckStatus.PASSED for check in record.checks)
        assert all(check.command for check in record.checks if check.name.startswith("python-"))

    def test_a_check_that_is_not_applicable_is_skipped_and_never_passed(self, tmp_path: Path) -> None:
        root = a_project(tmp_path, remote=False)
        write(root, "src/feature.py", CLEAN)

        run_check(a_done_check(root))

        assert self._checks(self._file(root))[DoneCheck.MERGE_CHECK].status == CheckStatus.SKIPPED

    def test_a_conflict_with_develop_writes_the_merge_failure_naming_each_file(self, tmp_path: Path) -> None:
        root = a_project(tmp_path, files=["src/app.py", "README.md"])
        push_to_origin(tmp_path, {"src/app.py": "print('theirs')\n", "README.md": "# Theirs\n"})
        write(root, "src/app.py", "print('mine')\n")
        write(root, "README.md", "# Mine\n")

        run_check(a_done_check(root))

        record = self._file(root).read()
        assert [check.name for check in record.checks] == [DoneCheck.MERGE_CHECK]
        assert record.checks[0].status == CheckStatus.FAILED
        assert sorted(str(failure.file) for failure in record.checks[0].failures) == ["README.md", "src/app.py"]

    def test_a_run_that_passes_keeps_the_report_and_the_event_of_today(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        write(root, "src/feature.py", CLEAN)

        report = run_check(a_done_check(root))

        assert report.passed
        assert [verdict.name for verdict in report.verdicts] == [
            DoneCheck.MERGE_CHECK,
            "python-install",
            "python-lint",
            "python-typecheck",
            "python-test",
        ]
        events = TicketProgressFile(TicketFlow(root).folder(TICKET_ID)).events()
        assert events == ["Done check: 5 passed, 0 failed, 0 not applicable"]

    def test_checking_again_replaces_the_file_and_it_follows_the_new_report(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        write(root, "src/feature.py", PLANTED)
        run_check(a_done_check(root))
        assert not self._file(root).read().passed

        write(root, "src/feature.py", CLEAN)
        report = run_check(a_done_check(root))

        assert report.passed
        assert self._file(root).read().passed
