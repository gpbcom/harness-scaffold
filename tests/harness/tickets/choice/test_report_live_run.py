"""The report reads the live runs before the milestone, so a run it lists live is never offered nor waited past.

At 16:53 on 2026-12-18 the report printed ``▶️ CAN START T3.32`` and ``T9.14: ✋ T6.08 starts now`` while it listed the
runs of T3.32 and T9.14, started seconds before, under 👥 Live runs: the milestone was read before the gate agents of
those runs named their tickets in their journals (L-115, TKT-9, TKT-16).
"""

from __future__ import annotations

# Standard library imports
import re
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.reports.progress.report.progress_report import ProgressReport
from tests.harness.progress.report.helpers import SECTIONS, a_repository, a_ticket_run
from tests.harness.tickets.choice.gate_starts_now import GateStartsNow
from tests.harness.tickets.choice.helpers import FIRST, GROUP, SECOND, THIRD, WIDE, write_wide_ticket_plans
from tests.harness.tickets.helpers import lines, run


def a_wide_ticket_repository(base: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    main = a_repository(base, monkeypatch)
    write_wide_ticket_plans(base, main)
    return main


class TestReportLiveRun:
    def test_a_run_whose_gate_starts_while_the_report_is_written_counts_as_starting(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = a_wide_ticket_repository(tmp_path, monkeypatch)
        a_ticket_run(tmp_path / "config", main, [{"type": "launched"}])
        text = ProgressReport(main, reader=GateStartsNow(SECOND)).render(main, GROUP).text
        waiting = text.split(SECTIONS[1])[1].split(SECTIONS[2])[0]
        live = text.split(SECTIONS[2])[1].split(SECTIONS[3])[0]
        assert f"### ⏳ {SECOND} · ticket-run" in live
        assert re.findall(r"▶️ CAN START (\S+)", text) == [FIRST, THIRD]
        assert f"✅ {SECOND}" not in waiting
        assert re.findall(r"✋ (T\d+\.\d{2}) starts now", waiting) == [SECOND]

    def test_next_and_check_agree_with_the_report_once_the_run_is_live(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = a_wide_ticket_repository(tmp_path, monkeypatch)
        a_ticket_run(tmp_path / "config", main, [{"type": "launched"}])
        ProgressReport(main, reader=GateStartsNow(SECOND)).render(main, GROUP)
        assert lines(run(main, "next", *GROUP)) == [FIRST, THIRD]
        refused = run(main, "check", "--ticket", WIDE)
        assert refused.returncode == 1
        assert f"{SECOND} starts now" in refused.stdout
