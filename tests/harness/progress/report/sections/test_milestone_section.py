from __future__ import annotations

# Standard library imports
import time
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.reports.progress.live.run_journal import RunJournal
from bootstrap_harness.reports.progress.models.report.group_facts import GroupFacts
from bootstrap_harness.reports.progress.report.sections.milestone_section import MilestoneSection
from bootstrap_harness.reports.progress.report.sections.runs_section import RunsSection
from bootstrap_harness.tickets.group.models.group_row import GroupRow
from tests.harness.progress.live.helpers import a_row, a_state_run, a_tool_use
from tests.harness.progress.report.helpers import (
    TICKET,
    a_repository,
    a_ticket_run,
    gate_done_verify_running,
    returned,
    running_ticket,
    started,
)
from tests.harness.progress.report.sections.fixed_pull_request import FixedPullRequest
from tests.harness.tickets.helpers import PHASE


def milestone_text(main: Path) -> str:
    section = MilestoneSection()
    return "\n".join(section.milestone_lines(main, section.facts(main, [PHASE])))


def review_line(main: Path, text: str) -> str:
    row = GroupRow(TICKET, "review", "Probe", [], False, [])
    facts = GroupFacts((PHASE,), 1, (row,), (), True)
    lines: List[str] = MilestoneSection(group_report=FixedPullRequest(text)).milestone_lines(main, facts)
    return next(line for line in lines if line.startswith("- ") and TICKET in line)


class TestMilestoneSection:
    def test_an_open_ticket_with_no_live_run_is_shown_stopped(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = a_repository(tmp_path, monkeypatch)
        running_ticket(main, ["K01"], [])
        text = milestone_text(main)
        assert f"- ⏹️ {TICKET}" in text
        assert "stopped: open, but no run of it is live" in text

    def test_an_open_ticket_whose_run_was_stopped_by_hand_is_counted_stopped_never_running(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = a_repository(tmp_path, monkeypatch)
        running_ticket(main, ["K01"], [])
        run = a_ticket_run(tmp_path / "config", main, gate_done_verify_running())
        assert f"- 🔄 {TICKET}" in milestone_text(main)
        RunJournal().record_stop(run, "the plan needs a change")
        text = milestone_text(main)
        assert f"- ⏹️ {TICKET}" in text
        assert "📊 🔄 running 0 · ⏹️ stopped 1 · " in text

    def test_an_open_ticket_with_a_live_run_is_shown_running(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = a_repository(tmp_path, monkeypatch)
        running_ticket(main, ["K01"], [])
        a_ticket_run(tmp_path / "config", main, gate_done_verify_running())
        text = milestone_text(main)
        assert f"- 🔄 {TICKET}" in text
        assert "running" in text
        assert "stopped: open" not in text

    def test_a_run_inside_a_long_tool_call_is_shown_running_never_stopped(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = a_repository(tmp_path, monkeypatch)
        running_ticket(main, ["K01"], ["K01"])
        quiet_s = 25 * 60
        call = a_row(time.time() - quiet_s, "m1", [a_tool_use("t1", "Bash", 60 * 60 * 1000)])
        events = [
            {"type": "launched"},
            started("a1", "gate runner", "Gate"),
            returned("a1", {"status": "done"}),
            started("a2", "verifier round 1", "Verify"),
        ]
        a_state_run(tmp_path / "config", main, events, {"a1": [], "a2": [call]}, age_s=quiet_s)
        section = RunsSection()
        live_runs = "\n".join(section.lines(main, section.live_runs(main, None)))
        assert "Bash call running for" in live_runs
        text = milestone_text(main)
        assert f"- 🔄 {TICKET}" in text
        assert "stopped: open" not in text

    @pytest.mark.parametrize("text", [" · #null ✅0 ❌0 ⏳0 ⏭️0", ""])
    def test_a_pull_request_line_without_a_number_adds_nothing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, text: str
    ) -> None:
        main = a_repository(tmp_path, monkeypatch)
        line = review_line(main, text)
        assert "#null" not in line
        assert "✅0" not in line

    def test_a_pull_request_line_with_a_number_is_kept_whole(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = a_repository(tmp_path, monkeypatch)
        assert " · #12 ✅3 ❌0 ⏳1 ⏭️0" in review_line(main, " · #12 ✅3 ❌0 ⏳1 ⏭️0")
