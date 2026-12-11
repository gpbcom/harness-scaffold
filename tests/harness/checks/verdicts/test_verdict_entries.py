from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.checks.check_commands import CheckCommands
from bootstrap_harness.checks.models.check_entry import CheckEntry
from bootstrap_harness.checks.models.check_status import CheckStatus
from bootstrap_harness.checks.ticket_checks import TicketChecks
from tests.harness.checks.recording_commands import RecordingCommands

TICKET = "T9.01"
COMMAND = ["uv", "run", "pytest", "tests"]
SHOWN = "$ uv run pytest tests"
EVIDENCE = f"docs/tickets/{TICKET}/tests-evidences/unit-tests.txt"


def checks_for(tmp_path: Path, code: int = 0, out: str = "") -> TicketChecks:
    return TicketChecks(
        TICKET, root=tmp_path, changed=["a.py"], runner=RecordingCommands(code, out), repository=tmp_path
    )


class TestVerdictEntries:
    def test_a_passing_command_records_a_passed_entry_with_its_evidence(self, tmp_path: Path) -> None:
        checks = checks_for(tmp_path)
        assert checks.check("Unit tests", COMMAND, "a.py") is True
        assert len(checks.entries) == 1
        entry = checks.entries[0]
        assert entry.name == "Unit tests"
        assert entry.status == CheckStatus.PASSED
        assert entry.exit_code == 0
        assert entry.command == SHOWN
        assert entry.output == EVIDENCE
        assert (tmp_path / entry.output).is_file()
        assert entry.failures == ()

    def test_a_failing_command_records_a_failed_entry_with_its_failures(self, tmp_path: Path) -> None:
        checks = checks_for(tmp_path, 1, "FAILED a.py::test_x\nassert 1 == 2")
        assert checks.check("Unit tests", COMMAND, "a.py") is False
        entry = checks.entries[0]
        assert entry.status == CheckStatus.FAILED
        assert entry.exit_code == 1
        assert entry.output == EVIDENCE
        assert entry.failures
        assert list(entry.failures) == checks.failures

    def test_an_entry_holds_only_the_failures_its_own_check_added(self, tmp_path: Path) -> None:
        checks = checks_for(tmp_path, 1, "boom")
        checks.check("First", COMMAND, "a.py")
        checks.check("Second", COMMAND, "b.py")
        first, second = checks.entries
        assert list(first.failures) + list(second.failures) == checks.failures
        assert {failure["check"] for failure in first.failures} == {"First"}
        assert {failure["check"] for failure in second.failures} == {"Second"}

    def test_a_command_that_times_out_records_a_timed_out_entry(self, tmp_path: Path) -> None:
        checks = checks_for(tmp_path, CheckCommands.TIMED_OUT_CODE, "timed out after 900 s")
        assert checks.check("Unit tests", COMMAND, "a.py") is False
        entry = checks.entries[0]
        assert entry.status == CheckStatus.TIMED_OUT
        assert entry.exit_code == 124
        assert checks.failures
        assert "Unit tests" not in checks.passed

    def test_record_without_problem_records_a_passed_entry(self, tmp_path: Path) -> None:
        checks = checks_for(tmp_path)
        assert checks.record("Unit tests", "all fine", []) is True
        entry = checks.entries[0]
        assert entry.status == CheckStatus.PASSED
        assert entry.exit_code is None
        assert entry.command == "# Unit tests"
        assert entry.output == EVIDENCE
        assert entry.failures == ()
        assert checks.passed == ["Unit tests"]

    def test_record_with_problems_records_a_failed_entry_with_its_failures(self, tmp_path: Path) -> None:
        checks = checks_for(tmp_path)
        assert checks.record("Unit tests", "bad", [("a.py", "one"), ("b.py", "two")]) is False
        entry = checks.entries[0]
        assert entry.status == CheckStatus.FAILED
        assert entry.exit_code is None
        assert entry.command == "# Unit tests"
        assert list(entry.failures) == checks.failures
        assert [failure["file"] for failure in entry.failures] == ["a.py", "b.py"]
        assert checks.passed == []

    def test_skip_records_a_skipped_entry_with_its_reason(self, tmp_path: Path) -> None:
        checks = checks_for(tmp_path)
        checks.skip("Playwright", "no screen changed")
        entry = checks.entries[0]
        assert entry.name == "Playwright"
        assert entry.status == CheckStatus.SKIPPED
        assert entry.exit_code is None
        assert entry.output == ""
        assert entry.reason == "no screen changed"
        assert entry.failures == ()
        assert checks.not_applicable == ["Playwright: no screen changed"]

    def test_entries_come_in_the_order_the_checks_were_recorded(self, tmp_path: Path) -> None:
        checks = checks_for(tmp_path)
        checks.check("One", COMMAND, "a.py")
        checks.skip("Two", "none")
        checks.record("Three", "ok", [])
        assert [entry.name for entry in checks.entries] == ["One", "Two", "Three"]

    def test_save_remembers_the_command_and_the_evidence_path(self, tmp_path: Path) -> None:
        checks = checks_for(tmp_path)
        checks.save("Unit tests", SHOWN, "cwd .", "out")
        assert checks.outputs == {"Unit tests": (SHOWN, EVIDENCE)}

    def test_the_passed_failures_and_not_applicable_lists_are_unchanged(self, tmp_path: Path) -> None:
        checks = checks_for(tmp_path)
        checks.check("Ok", COMMAND, "a.py")
        checks.skip("Skipped", "why")
        checks.record("Recorded", "bad", [("a.py", "detail")])
        assert checks.passed == ["Ok"]
        assert checks.not_applicable == ["Skipped: why"]
        assert [failure["check"] for failure in checks.failures] == ["Recorded"]

    @pytest.mark.parametrize(
        ("status", "passed"),
        [
            (CheckStatus.PASSED, True),
            (CheckStatus.FAILED, False),
            (CheckStatus.SKIPPED, False),
            (CheckStatus.TIMED_OUT, False),
        ],
    )
    def test_an_entry_passed_only_with_the_passed_status(self, status: CheckStatus, passed: bool) -> None:
        assert CheckEntry("n", "c", 0, status, "").passed is passed

    def test_an_entry_converts_to_json(self) -> None:
        failure = {"check": "n", "file": "a.py", "detail": "d", "environment": False}
        entry = CheckEntry("n", "$ c", 124, CheckStatus.TIMED_OUT, "docs/x.txt", "note", (failure,))
        data = entry.to_json()
        assert data == {
            "name": "n",
            "command": "$ c",
            "exit_code": 124,
            "status": "timed-out",
            "output": "docs/x.txt",
            "reason": "note",
            "failures": [failure],
        }
        assert isinstance(data["failures"], list)

    def test_an_entry_without_exit_code_converts_it_to_none(self) -> None:
        data = CheckEntry("n", "", None, CheckStatus.SKIPPED, "", "why").to_json()
        assert data["exit_code"] is None
        assert data["failures"] == []

    def test_the_status_values(self) -> None:
        values: List[str] = [status.value for status in CheckStatus]
        assert values == ["passed", "failed", "skipped", "timed-out"]
