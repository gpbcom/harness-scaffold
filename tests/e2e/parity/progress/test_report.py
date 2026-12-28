from __future__ import annotations

from datetime import UTC, datetime, timedelta
from io import StringIO
from pathlib import Path
from typing import ClassVar, List, Set

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.progress.report import ProgressReportPrinter
from hscaffold.engine.orchestrator.limit.machine.meter import MachineMeter
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.engine.orchestrator.run.progress.progress import ProgressReporter
from hscaffold.engine.orchestrator.run.progress.source.source import ProgressSource
from hscaffold.engine.orchestrator.run.progress.state.state import AgentStateJudge
from hscaffold.model.engine.orchestrator.run.progress.agent.evidence.evidence import AgentEvidence
from hscaffold.model.engine.orchestrator.run.progress.agent.line.enums import AgentLineState
from hscaffold.model.engine.orchestrator.run.progress.agent.line.line import ProgressAgentLine
from hscaffold.model.engine.orchestrator.run.progress.run.evidence.evidence import RunEvidence
from hscaffold.model.engine.orchestrator.run.progress.run.snapshot.snapshot import RunSnapshot
from hscaffold.module.rule.status.line import StatusLine
from tests.engine.orchestrator.run.progress.evidence_stand_in import EvidenceSourceStandIn
from tests.module.ticket.run.helpers import git


class TestProgressParity:
    NOW: ClassVar[datetime] = datetime(2026, 1, 15, 12, 0, tzinfo=UTC)

    def a_snapshot(self) -> RunSnapshot:
        agents = [
            ProgressAgentLine(
                task_id=f"K0{number}",
                agent="implementer",
                tier="mid",
                state=AgentLineState.RUNNING,
                doing=f"doing-work-{number}",
                result="pending",
                tokens=1000 * number,
            )
            for number in range(1, 3)
        ]
        return RunSnapshot(
            ticket_id="T5.05", title="Sample", wave=1, waves=2, elapsed_s=65.0, agents=agents, integrated=1, tasks=4
        )

    def test_a_running_ticket_is_reported_every_two_minutes(
        self,
        console_output: StringIO,
        printing_console: TerminalConsole,
        machine_meter: MachineMeter,
    ) -> None:
        """Proves the parity row of ``TKT-9``."""
        seconds = iter([0.0, 60.0, 120.0, 180.0, 240.0])
        reporter = ProgressReporter(
            EvidenceSourceStandIn(self.a_snapshot()),
            machine_meter,
            ProgressReportPrinter(printing_console),
            clock=lambda: next(seconds),
        )
        reporter.arm()

        assert [reporter.tick() for _ in range(4)] == [False, True, False, True]
        text = console_output.getvalue()
        assert text.count("doing-work-1") == 2
        assert "CPU 37%" in text
        assert "RAM" in text
        assert "Integrated 1 of 4 tasks" in text

    @pytest.mark.parametrize(("live", "expected"), [(True, "silent for 10 minutes"), (False, "stopped")])
    def test_a_report_tells_a_silent_agent_and_a_stopped_run(
        self,
        live: bool,
        expected: str,
        console_output: StringIO,
        printing_console: TerminalConsole,
        machine_meter: MachineMeter,
    ) -> None:
        """Proves the parity row of ``TKT-9``."""
        evidence = RunEvidence(
            live=live,
            agents=[AgentEvidence(task_id="K01", last_row_at=self.NOW - timedelta(minutes=10))],
        )
        reporter = ProgressReporter(
            EvidenceSourceStandIn(self.a_snapshot(), evidence),
            machine_meter,
            ProgressReportPrinter(printing_console),
            clock=lambda: 0.0,
            judge=AgentStateJudge(now=lambda: self.NOW),
        )

        reporter.report_now()

        (line,) = [item for item in console_output.getvalue().splitlines() if item.startswith("K01")]
        assert expected in line

    @pytest.mark.xfail(strict=True, reason="The engine lacks a progress source that reads the journal of a run.")
    def test_the_journal_of_a_run_can_be_reported(self, command_options: List[Set[str]]) -> None:
        """Proves the parity rows of ``TKT-9`` and ``.claude/scripts/reports/progress.py``."""
        assert command_options, "The application of the engine was not built."
        sources = [item for item in ProgressSource.__subclasses__() if item.__module__.startswith("hscaffold.")]

        assert sources, "No source of the engine reads the journal of a run into a progress report."

    @pytest.mark.xfail(strict=True, reason="The engine lacks a command that times the person's code review.")
    def test_the_code_review_of_the_person_can_be_timed(self, command_options: List[Set[str]]) -> None:
        """Proves the parity row of ``progress-review``."""
        assert any({"--start", "--end"} <= options for options in command_options)

    @pytest.mark.xfail(strict=True, reason="The engine lacks a command that records a run stopped by hand.")
    def test_a_run_stopped_by_hand_can_be_recorded(self, command_options: List[Set[str]]) -> None:
        """Proves the parity row of ``progress-stop``."""
        assert any({"--run", "--reason"} <= options for options in command_options)

    def test_the_status_line_shows_the_branch_the_running_tickets_and_the_board(
        self, tmp_path: Path, console_output: StringIO, printing_console: TerminalConsole
    ) -> None:
        """Proves the parity row of ``.claude/scripts/reports/statusline.py``."""
        git(tmp_path, "init", "-q", "-b", "feature/tickets")
        recorder = JournalRecorder(tmp_path / ".git", "T5.05")
        recorder.begin(["src/a.py"], [{"id": "K01", "title": "One", "brief": "Build K01."}])
        recorder.task_started("K01")

        StatusLine(printing_console).draw(tmp_path)

        line = console_output.getvalue().strip()
        assert line == "branch feature/tickets  running T5.05  board unknown"
