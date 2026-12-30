from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import List, Optional, Set

# Third-party imports
import pytest

# First-party imports
from hscaffold.module.rule.efficiency.report.report import EfficiencyReportFile
from hscaffold.module.ticket.start.rule.phase.phase import StartPhaseGate
from tests.e2e.parity.progress.test_efficiency import TestEfficiencyParity as EfficiencyParity
from tests.module.ticket.group.run.helpers import write_roadmap
from tests.module.ticket.start.rule.rule.helpers import a_repository, a_row, merge


class TestStartPhaseGate:
    VALID: str = EfficiencyParity.REPORT
    BROKEN: str = VALID.replace("2 tickets, 2 done.", "9999 tokens, TODO.")
    FINISHED: Set[str] = {"T1.01", "T1.02"}

    def a_finished_phase(self, folder: Path, report: Optional[str] = None) -> Path:
        root = a_repository(folder / "project")
        write_roadmap(root, {ticket: [] for ticket in sorted(self.FINISHED)})
        for ticket in sorted(self.FINISHED):
            merge(root, ticket)
        if report is not None:
            EfficiencyReportFile(root).write("P1", report)
        return root

    @pytest.mark.parametrize(
        ("ticket", "expected"),
        [("T2.01", "P1"), ("T10.03", "P9"), ("T1.01", "P0"), ("T0.05", None)],
    )
    def test_the_previous_phase_of_a_ticket_is_the_one_before_its_own(
        self, tmp_path: Path, ticket: str, expected: Optional[str]
    ) -> None:
        assert StartPhaseGate(tmp_path).previous(ticket) == expected

    def test_a_done_phase_without_its_report_refuses_a_ticket_of_the_next_one(self, tmp_path: Path) -> None:
        root = a_repository(tmp_path / "project")
        merge(root, "T1.01")

        reason = asyncio.run(StartPhaseGate(root).reason(a_row("T2.01"), {"T1.01"}))

        assert reason == StartPhaseGate.REASON.format(phase="P1")
        assert "efficiency" in reason.lower()
        assert "hscaffold rule efficiency check --phase P1" in reason

    def test_a_done_phase_with_a_valid_report_lets_the_next_one_start(self, tmp_path: Path) -> None:
        root = self.a_finished_phase(tmp_path, self.VALID)
        gate = StartPhaseGate(root)

        assert asyncio.run(gate.valid("P1")) is True
        assert asyncio.run(gate.reason(a_row("T2.01"), self.FINISHED)) is None

    @pytest.mark.parametrize("report", [None, BROKEN], ids=["missing", "failing-the-check"])
    def test_a_report_that_is_not_valid_gives_the_reason(self, tmp_path: Path, report: Optional[str]) -> None:
        root = self.a_finished_phase(tmp_path, report)
        gate = StartPhaseGate(root)

        assert asyncio.run(gate.valid("P1")) is False
        assert asyncio.run(gate.reason(a_row("T2.01"), self.FINISHED)) == StartPhaseGate.REASON.format(phase="P1")

    def test_a_previous_phase_with_a_ticket_left_does_not_refuse(self, tmp_path: Path) -> None:
        root = a_repository(tmp_path / "project")
        write_roadmap(root, {"T1.01": [], "T1.02": []})
        merge(root, "T1.01")

        assert asyncio.run(StartPhaseGate(root).reason(a_row("T2.01"), {"T1.01"})) is None

    def test_a_previous_phase_with_no_ticket_does_not_refuse(self, tmp_path: Path) -> None:
        root = a_repository(tmp_path / "project")
        write_roadmap(root, {"T1.01": []})

        assert asyncio.run(StartPhaseGate(root).reason(a_row("T1.01"), set())) is None

    def test_a_gate_that_is_not_required_never_refuses(self, tmp_path: Path) -> None:
        root = self.a_finished_phase(tmp_path)

        assert asyncio.run(StartPhaseGate(root, required=False).reason(a_row("T2.01"), self.FINISHED)) is None

    @pytest.mark.parametrize(
        ("roadmap", "expected"),
        [
            (["T1.02", "T1.01", "T2.01"], ["T1.01", "T1.02", "T1.03", "T1.10"]),
            ([], ["T1.01", "T1.03", "T1.10"]),
        ],
        ids=["with-a-roadmap", "without-a-roadmap"],
    )
    def test_the_tickets_of_a_phase_are_the_roadmap_ones_and_the_done_ones_sorted(
        self, tmp_path: Path, roadmap: List[str], expected: List[str]
    ) -> None:
        if roadmap:
            write_roadmap(tmp_path, {ticket: [] for ticket in roadmap})
        done = {"T1.10", "T1.03", "T1.01", "T2.05", "T10.01"}

        assert StartPhaseGate(tmp_path).tickets("P1", done) == expected
