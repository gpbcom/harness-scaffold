from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from bootstrap_harness.reports.phases.phase_gate import PhaseGate

TICKETS = ["T0.01", "T1.01"]


class TestPhaseGate:
    def test_a_later_phase_waits_for_the_report_of_a_done_phase(self, tmp_path: Path) -> None:
        found = PhaseGate().gate_problems(tmp_path, TICKETS, {"T0.01"}, "T1.01")
        assert len(found) == 1
        assert found[0].startswith("P0 is done, so T1.01 of P1 waits for its harness-efficiency report: ")
        assert "docs/tickets/HARNESS-EFFICIENCY-P0.md is missing" in found[0]

    def test_a_ticket_of_the_done_phase_itself_is_never_held(self, tmp_path: Path) -> None:
        assert PhaseGate().gate_problems(tmp_path, TICKETS, {"T0.01"}, "T0.01") == []

    def test_a_phase_still_running_holds_nothing(self, tmp_path: Path) -> None:
        assert PhaseGate().gate_problems(tmp_path, TICKETS, set(), "T1.01") == []

    def test_a_report_with_no_lever_is_refused(self, tmp_path: Path) -> None:
        folder = tmp_path / "docs" / "tickets"
        folder.mkdir(parents=True)
        (folder / "HARNESS-EFFICIENCY-P0.md").write_text("# P0\n", encoding="utf-8")
        found = PhaseGate().gate_problems(tmp_path, TICKETS, {"T0.01"}, "T1.01")
        assert any("no status callout" in problem for problem in found)
        assert any("the levers table has no lever" in problem for problem in found)
