from __future__ import annotations

# Standard library imports
import json
from pathlib import Path

# First-party imports
from bootstrap_harness.checks.models.check_base import CheckBase
from bootstrap_harness.checks.ticket_verifier import TicketVerifier
from bootstrap_harness.checks.verdicts.times_file import CheckTimesFile
from bootstrap_harness.checks.verdicts.verdict_file import VerdictFile
from tests.harness.checks.recording_commands import RecordingCommands

TICKET = "T9.01"


def a_verifier(root: Path) -> TicketVerifier:
    folder = root / "docs" / "tickets" / TICKET
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "PLAN.md").write_text("# Plan\n", encoding="utf-8")
    return TicketVerifier(RecordingCommands(0, "ok"), repository=root)


class TestVerdictTimes:
    def test_each_command_check_holds_when_it_ran_and_how_long(self, tmp_path: Path) -> None:
        verifier = a_verifier(tmp_path)
        verifier.slot_wait_s = 42.0
        verifier.conflict_checks(TICKET, CheckBase("a" * 40, "b" * 40, "c" * 40, ""), ["src/a.py"])
        written = VerdictFile(tmp_path).read(TICKET)
        assert written["slot_wait_s"] == 42.0
        checks = {str(check["name"]): check for check in written["checks"]}  # type: ignore[union-attr, index]
        ran = checks["ticket refs"]
        assert ran["started"] <= ran["ended"]  # type: ignore[operator]
        assert ran["started"]
        assert ran["duration_s"] >= 0  # type: ignore[operator]
        assert "duration_s" not in checks["onto develop"]

    def test_every_run_that_took_a_slot_is_kept_and_a_reused_one_adds_nothing(self, tmp_path: Path) -> None:
        for waited in (5.0, 7.0):
            verifier = a_verifier(tmp_path)
            verifier.slot_wait_s = waited
            verifier.slot_checks(TICKET, "held")
        a_verifier(tmp_path).reused_checks(TICKET, {"tree": "t", "at": "now", "passed_checks": []}, root=tmp_path)
        runs = CheckTimesFile(tmp_path).runs(TICKET)
        assert [run["slot_wait_s"] for run in runs] == [5.0, 7.0]
        document = json.loads(CheckTimesFile(tmp_path).path(TICKET).read_text(encoding="utf-8"))
        assert document["ticket"] == TICKET
        assert "slot_wait_s" not in VerdictFile(tmp_path).read(TICKET)
