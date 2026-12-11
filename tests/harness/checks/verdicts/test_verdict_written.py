from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List

# First-party imports
from bootstrap_harness.checks.models.check_base import CheckBase
from bootstrap_harness.checks.ticket_verifier import TicketVerifier
from bootstrap_harness.checks.verdicts.verdict_file import VerdictFile
from bootstrap_harness.models.json_types import JsonTypes
from tests.harness.checks.recording_commands import RecordingCommands

TICKET = "T9.01"
FILES = ["src/a.py", "src/b.py"]
RECORDED = {
    "key": "k",
    "tree": "tree1",
    "at": "2026-01-01T00:00:00",
    "passed_checks": ["ruff check", "pytest"],
    "not_applicable": ["mypy: no Python source"],
}


def a_base() -> CheckBase:
    return CheckBase(head="a" * 40, develop="b" * 40, merge_base="c" * 40, reason="")


def a_repository(root: Path, plan: bool = True) -> None:
    folder = root / "docs" / "tickets" / TICKET
    folder.mkdir(parents=True)
    (folder / "TICKET.md").write_text("# Ticket\n", encoding="utf-8")
    if plan:
        (folder / "PLAN.md").write_text("# Plan\n", encoding="utf-8")


def by_name(checks: List[JsonTypes.Object]) -> Dict[str, JsonTypes.Object]:
    return {str(check["name"]): check for check in checks}


class TestVerdictWritten:
    def test_a_conflict_returns_the_same_keys_as_today(self, tmp_path: Path) -> None:
        a_repository(tmp_path)
        verifier = TicketVerifier(RecordingCommands(0, "ok"), repository=tmp_path)
        verdict = verifier.conflict_checks(TICKET, a_base(), FILES)
        assert set(verdict) == {"passed", "failures", "not_applicable", "passed_checks"}
        assert verdict["passed"] is False

    def test_a_conflict_writes_the_onto_develop_check_as_failed(self, tmp_path: Path) -> None:
        a_repository(tmp_path)
        verifier = TicketVerifier(RecordingCommands(0, "ok"), repository=tmp_path)
        verdict = verifier.conflict_checks(TICKET, a_base(), FILES)
        written = VerdictFile(tmp_path).read(TICKET)
        checks = by_name(written["checks"])
        assert checks["onto develop"]["status"] == "failed"
        assert len(checks["onto develop"]["failures"]) == len(verdict["failures"])
        assert written["passed"] is False

    def test_a_conflict_writes_the_documents_checks_with_command_exit_code_and_output(self, tmp_path: Path) -> None:
        a_repository(tmp_path)
        verifier = TicketVerifier(RecordingCommands(0, "ok"), repository=tmp_path)
        verifier.conflict_checks(TICKET, a_base(), FILES)
        checks = by_name(VerdictFile(tmp_path).read(TICKET)["checks"])
        for name in ("ticket refs", "plan view"):
            assert checks[name]["status"] == "passed"
            assert checks[name]["exit_code"] == 0
            assert checks[name]["command"]
            assert checks[name]["output"]

    def test_a_conflict_without_a_plan_writes_no_plan_view_check(self, tmp_path: Path) -> None:
        a_repository(tmp_path, plan=False)
        verifier = TicketVerifier(RecordingCommands(0, "ok"), repository=tmp_path)
        verifier.conflict_checks(TICKET, a_base(), FILES)
        assert "plan view" not in by_name(VerdictFile(tmp_path).read(TICKET)["checks"])

    def test_the_routes_equal_the_returned_failures(self, tmp_path: Path) -> None:
        a_repository(tmp_path)
        verifier = TicketVerifier(RecordingCommands(0, "ok"), repository=tmp_path)
        verdict = verifier.conflict_checks(TICKET, a_base(), FILES)
        assert VerdictFile(tmp_path).routes(TICKET) == verdict["failures"]

    def test_a_reused_verdict_is_returned_unchanged_with_reused(self, tmp_path: Path) -> None:
        a_repository(tmp_path)
        verifier = TicketVerifier(RecordingCommands(0, "ok"), repository=tmp_path)
        verdict = verifier.reused_checks(TICKET, RECORDED, root=tmp_path)
        assert verdict["reused"] == {"tree": "tree1", "at": "2026-01-01T00:00:00"}
        assert verdict["passed"] is True
        assert verdict["not_applicable"] == ["mypy: no Python source"]
        assert verdict["passed_checks"][:2] == ["ruff check", "pytest"]

    def test_a_reused_verdict_writes_each_reused_check_then_the_documents_checks(self, tmp_path: Path) -> None:
        a_repository(tmp_path)
        verifier = TicketVerifier(RecordingCommands(0, "ok"), repository=tmp_path)
        verifier.reused_checks(TICKET, RECORDED, root=tmp_path)
        written = VerdictFile(tmp_path).read(TICKET)
        checks = by_name(written["checks"])
        names = [check["name"] for check in written["checks"]]
        for name in ("ruff check", "pytest"):
            assert checks[name]["status"] == "passed"
            assert checks[name]["exit_code"] is None
            assert "reused" in str(checks[name]["reason"])
            assert "2026-01-01T00:00:00" in str(checks[name]["reason"])
        assert checks["mypy"]["status"] == "skipped"
        assert checks["mypy"]["reason"] == "no Python source"
        assert names.index("ruff check") < names.index("ticket refs")
        assert names.index("mypy") < names.index("ticket refs")
        assert "plan view" in checks
        assert written["reused"] == {"tree": "tree1", "at": "2026-01-01T00:00:00"}
        assert written["passed"] is True

    def test_a_skipped_check_without_a_reason_keeps_its_whole_text_as_its_name(self, tmp_path: Path) -> None:
        a_repository(tmp_path)
        verifier = TicketVerifier(RecordingCommands(0, "ok"), repository=tmp_path)
        recorded = {"key": "k", "tree": "t", "at": "now", "passed_checks": [], "not_applicable": ["lint"]}
        verifier.reused_checks(TICKET, recorded, root=tmp_path)
        checks = by_name(VerdictFile(tmp_path).read(TICKET)["checks"])
        assert checks["lint"]["status"] == "skipped"
        assert checks["lint"]["reason"] == ""

    def test_a_timed_out_command_is_written_as_timed_out_and_the_file_fails(self, tmp_path: Path) -> None:
        a_repository(tmp_path)
        verifier = TicketVerifier(RecordingCommands(code=124, out="timed out after 900 s"), repository=tmp_path)
        verdict = verifier.conflict_checks(TICKET, a_base(), FILES)
        written = VerdictFile(tmp_path).read(TICKET)
        checks = by_name(written["checks"])
        assert checks["ticket refs"]["status"] == "timed-out"
        assert checks["plan view"]["status"] == "timed-out"
        assert written["passed"] is False
        assert verdict["passed"] is False

    def test_write_verdict_returns_the_path_of_the_verdict_file(self, tmp_path: Path) -> None:
        a_repository(tmp_path)
        verifier = TicketVerifier(RecordingCommands(0, "ok"), repository=tmp_path)
        checks = verifier.new_checks(TICKET, tmp_path, [])
        verdict = verifier.verdict_of(checks)
        path = verifier.write_verdict(checks, verdict)
        assert path.name == "verdict.json"
        assert path == VerdictFile(tmp_path).path(TICKET)
        assert path.is_file()
