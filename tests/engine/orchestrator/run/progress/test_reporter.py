from __future__ import annotations

# Standard library imports
import logging
import re
from datetime import UTC, datetime, timedelta
from typing import Callable, List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.progress.report import ProgressReportPrinter
from hscaffold.engine.orchestrator.limit.machine.meter import MachineMeter
from hscaffold.engine.orchestrator.run.progress.progress import ProgressReporter
from hscaffold.engine.orchestrator.run.progress.state.state import AgentStateJudge
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.engine.orchestrator.run.progress.agent.evidence.evidence import AgentEvidence
from hscaffold.model.engine.orchestrator.run.progress.run.evidence.evidence import RunEvidence
from hscaffold.model.engine.orchestrator.run.progress.run.snapshot.snapshot import RunSnapshot
from tests.engine.orchestrator.run.progress.conftest import ConsoleKit
from tests.engine.orchestrator.run.progress.evidence_stand_in import EvidenceSourceStandIn
from tests.engine.orchestrator.run.progress.source_stand_in import ProgressSourceStandIn

Clock = Callable[[List[float]], Callable[[], float]]
NOW = datetime(2026, 1, 15, 12, 0, tzinfo=UTC)


def build(
    kit: ConsoleKit,
    source: ProgressSourceStandIn,
    meter: MachineMeter,
    clock: Callable[[], float],
    config: Optional[OrchestratorConfig] = None,
) -> ProgressReporter:
    return ProgressReporter(source, meter, ProgressReportPrinter(kit.console), config=config, clock=clock)


def printed(kit: ConsoleKit, source: ProgressSourceStandIn, meter: MachineMeter) -> List[str]:
    start = len(kit.out.getvalue())
    reporter = ProgressReporter(
        source,
        meter,
        ProgressReportPrinter(kit.console),
        clock=lambda: 0.0,
        judge=AgentStateJudge(now=lambda: NOW),
    )
    reporter.report_now()
    return kit.out.getvalue()[start:].splitlines()


def agent_line(lines: List[str], task_id: str) -> str:
    (line,) = [item for item in lines if item.startswith(task_id)]
    return line


class TestProgressReporter:
    def test_two_reports_print_in_five_ticks_at_120_and_240(
        self,
        plain_kit: ConsoleKit,
        four_agent_snapshot: RunSnapshot,
        machine_meter: MachineMeter,
        listed_clock: Clock,
    ) -> None:
        clock = listed_clock([0, 60, 120, 180, 240, 250])
        reporter = build(
            plain_kit,
            ProgressSourceStandIn(four_agent_snapshot),
            machine_meter,
            clock,
            OrchestratorConfig.model_validate({"report-interval-s": 120, "max-agents": 8}),
        )
        reporter.arm()
        results = [reporter.tick() for _ in range(5)]
        assert results == [False, True, False, True, False]
        assert re.findall(r"report (\d+)", plain_kit.out.getvalue()) == ["1", "2"]

    def test_each_report_has_four_agent_lines_and_the_machine_line(
        self,
        plain_kit: ConsoleKit,
        four_agent_snapshot: RunSnapshot,
        machine_meter: MachineMeter,
        listed_clock: Clock,
    ) -> None:
        reporter = build(plain_kit, ProgressSourceStandIn(four_agent_snapshot), machine_meter, listed_clock([0]))
        reporter.report_now()
        lines = plain_kit.out.getvalue().splitlines()
        for number in range(1, 5):
            (line,) = [item for item in lines if f"K0{number}" in item]
            assert f"doing-work-{number}" in line
        assert "900" not in "".join(lines[:1])
        assert any("901" in line and "pending" in line for line in lines)
        assert any("K04" in line and "not known" in line for line in lines)
        assert any("CPU 37%" in line and "RAM" in line for line in lines)

    def test_a_tick_before_arm_arms_and_prints_nothing(
        self,
        plain_kit: ConsoleKit,
        four_agent_snapshot: RunSnapshot,
        machine_meter: MachineMeter,
        listed_clock: Clock,
    ) -> None:
        reporter = build(plain_kit, ProgressSourceStandIn(four_agent_snapshot), machine_meter, listed_clock([10]))
        assert reporter.last_report_at is None
        assert reporter.tick() is False
        assert reporter.last_report_at == 10
        assert plain_kit.out.getvalue() == ""

    def test_a_late_tick_prints_one_report_only(
        self,
        plain_kit: ConsoleKit,
        four_agent_snapshot: RunSnapshot,
        machine_meter: MachineMeter,
        listed_clock: Clock,
    ) -> None:
        reporter = build(plain_kit, ProgressSourceStandIn(four_agent_snapshot), machine_meter, listed_clock([0, 500]))
        reporter.arm()
        assert reporter.tick() is True
        assert re.findall(r"report (\d+)", plain_kit.out.getvalue()) == ["1"]

    def test_the_default_interval_is_120_seconds(
        self,
        plain_kit: ConsoleKit,
        four_agent_snapshot: RunSnapshot,
        machine_meter: MachineMeter,
        listed_clock: Clock,
    ) -> None:
        reporter = build(
            plain_kit, ProgressSourceStandIn(four_agent_snapshot), machine_meter, listed_clock([0, 119, 120])
        )
        reporter.arm()
        assert reporter.config.report_interval_s == 120
        assert [reporter.tick(), reporter.tick()] == [False, True]

    def test_a_configured_interval_of_30_reports_at_30(
        self,
        plain_kit: ConsoleKit,
        four_agent_snapshot: RunSnapshot,
        machine_meter: MachineMeter,
        listed_clock: Clock,
    ) -> None:
        reporter = build(
            plain_kit,
            ProgressSourceStandIn(four_agent_snapshot),
            machine_meter,
            listed_clock([0, 29, 30]),
            OrchestratorConfig.model_validate({"report-interval-s": 30, "max-agents": 8}),
        )
        reporter.arm()
        assert [reporter.tick(), reporter.tick()] == [False, True]

    @pytest.mark.parametrize("kit_name", ["plain_kit", "no_color_kit"])
    def test_plain_and_no_color_output_has_no_escape_and_no_carriage_return(
        self,
        kit_name: str,
        request: pytest.FixtureRequest,
        four_agent_snapshot: RunSnapshot,
        machine_meter: MachineMeter,
        listed_clock: Clock,
    ) -> None:
        kit: ConsoleKit = request.getfixturevalue(kit_name)
        build(kit, ProgressSourceStandIn(four_agent_snapshot), machine_meter, listed_clock([0])).report_now()
        output = kit.out.getvalue()
        assert output != ""
        assert "\x1b" not in output
        assert "\r" not in output

    def test_a_failing_source_gives_a_report_without_a_snapshot(
        self, plain_kit: ConsoleKit, machine_meter: MachineMeter, listed_clock: Clock
    ) -> None:
        reporter = build(plain_kit, ProgressSourceStandIn(fail=True), machine_meter, listed_clock([0, 120]))
        reporter.arm()
        assert reporter.tick() is True
        output = plain_kit.out.getvalue()
        assert reporter.build_report().snapshot is None
        assert "not known" in output
        assert "CPU 37%" in output
        assert "RAM" in output

    def test_a_cpu_reader_that_raises_prints_cpu_not_known(
        self,
        plain_kit: ConsoleKit,
        four_agent_snapshot: RunSnapshot,
        failing_cpu_meter: MachineMeter,
        listed_clock: Clock,
    ) -> None:
        reporter = build(plain_kit, ProgressSourceStandIn(four_agent_snapshot), failing_cpu_meter, listed_clock([0]))
        reporter.report_now()
        assert "CPU not known" in plain_kit.out.getvalue()

    def test_report_now_prints_one_report_and_returns_it_with_the_readings(
        self,
        plain_kit: ConsoleKit,
        four_agent_snapshot: RunSnapshot,
        machine_meter: MachineMeter,
        listed_clock: Clock,
    ) -> None:
        config = OrchestratorConfig()
        reporter = build(
            plain_kit, ProgressSourceStandIn(four_agent_snapshot), machine_meter, listed_clock([0]), config
        )
        report = reporter.report_now()
        assert report.number == 1
        assert report.snapshot == four_agent_snapshot
        assert report.machine.cpu_percent == 37.0
        assert report.machine.memory_total_bytes == 16_000_000_000
        assert report.limits == config
        assert re.findall(r"report (\d+)", plain_kit.out.getvalue()) == ["1"]

    def test_build_report_reads_the_source_once_and_the_meter_once(
        self, plain_kit: ConsoleKit, four_agent_snapshot: RunSnapshot, listed_clock: Clock
    ) -> None:
        cpu_reads: List[float] = []

        def cpu() -> float:
            cpu_reads.append(1.0)
            return 10.0

        source = ProgressSourceStandIn(four_agent_snapshot)
        meter = MachineMeter(cpu_reader=cpu, memory_reader=lambda: (1, 2))
        build(plain_kit, source, meter, listed_clock([0])).build_report()
        assert source.reads == 1
        assert len(cpu_reads) == 1
        assert plain_kit.out.getvalue() == ""

    def test_an_agent_on_a_long_tool_call_within_its_timeout_prints_as_running(
        self, plain_kit: ConsoleKit, four_agent_snapshot: RunSnapshot, machine_meter: MachineMeter
    ) -> None:
        started = NOW - timedelta(minutes=20)
        evidence = RunEvidence(
            agents=[AgentEvidence(task_id="K01", last_row_at=started, call_started_at=started, call_timeout_s=3600)]
        )
        lines = printed(plain_kit, EvidenceSourceStandIn(four_agent_snapshot, evidence), machine_meter)
        baseline = printed(plain_kit, ProgressSourceStandIn(four_agent_snapshot), machine_meter)
        assert "[>] running doing-work-1" in agent_line(lines, "K01")
        assert agent_line(lines, "K01") == agent_line(baseline, "K01")

    def test_an_agent_with_no_row_past_the_silence_limit_prints_as_silent(
        self, plain_kit: ConsoleKit, four_agent_snapshot: RunSnapshot, machine_meter: MachineMeter
    ) -> None:
        evidence = RunEvidence(agents=[AgentEvidence(task_id="K01", last_row_at=NOW - timedelta(minutes=10))])
        lines = printed(plain_kit, EvidenceSourceStandIn(four_agent_snapshot, evidence), machine_meter)
        assert "[!] warning silent for 10 minutes" in agent_line(lines, "K01")

    def test_an_agent_at_its_turn_limit_prints_as_capped_with_its_turns(
        self, plain_kit: ConsoleKit, four_agent_snapshot: RunSnapshot, machine_meter: MachineMeter
    ) -> None:
        evidence = RunEvidence(agents=[AgentEvidence(task_id="K01", last_row_at=NOW, turns=80, turn_limit=80)])
        lines = printed(plain_kit, EvidenceSourceStandIn(four_agent_snapshot, evidence), machine_meter)
        assert "[lock] refused capped, 80 of 80 turns" in agent_line(lines, "K01")

    def test_two_tasks_blocking_each_other_print_as_deadlocked_with_the_other(
        self, plain_kit: ConsoleKit, four_agent_snapshot: RunSnapshot, machine_meter: MachineMeter
    ) -> None:
        evidence = RunEvidence(
            agents=[
                AgentEvidence(task_id="K02", blocked_by=["K04"]),
                AgentEvidence(task_id="K04", blocked_by=["K02"]),
            ]
        )
        lines = printed(plain_kit, EvidenceSourceStandIn(four_agent_snapshot, evidence), machine_meter)
        assert "[x] failed deadlocked with K04" in agent_line(lines, "K02")
        assert "[x] failed deadlocked with K02" in agent_line(lines, "K04")

    def test_a_run_that_is_not_live_prints_a_header_that_ends_with_stopped(
        self, plain_kit: ConsoleKit, four_agent_snapshot: RunSnapshot, machine_meter: MachineMeter
    ) -> None:
        source = EvidenceSourceStandIn(four_agent_snapshot, RunEvidence(live=False))
        header = printed(plain_kit, source, machine_meter)[0]
        assert header.endswith("report 1   stopped")

    def test_one_failed_agent_marks_its_line_and_never_the_run(
        self, plain_kit: ConsoleKit, four_agent_snapshot: RunSnapshot, machine_meter: MachineMeter
    ) -> None:
        evidence = RunEvidence(agents=[AgentEvidence(task_id="K03", failed=True)])
        lines = printed(plain_kit, EvidenceSourceStandIn(four_agent_snapshot, evidence), machine_meter)
        baseline = printed(plain_kit, ProgressSourceStandIn(four_agent_snapshot), machine_meter)
        assert "[x] failed failed" in agent_line(lines, "K03")
        assert "failed" not in lines[0]
        assert "stopped" not in lines[0]
        for task_id in ("K01", "K02", "K04"):
            assert agent_line(lines, task_id) == agent_line(baseline, task_id)

    def test_evidence_that_shows_no_state_leaves_the_report_unchanged(
        self, plain_kit: ConsoleKit, four_agent_snapshot: RunSnapshot, machine_meter: MachineMeter
    ) -> None:
        evidence = RunEvidence(
            agents=[
                AgentEvidence(task_id=f"K0{number}", last_row_at=NOW - timedelta(minutes=1), turns=10, turn_limit=80)
                for number in range(1, 5)
            ]
        )
        lines = printed(plain_kit, EvidenceSourceStandIn(four_agent_snapshot, evidence), machine_meter)
        assert lines == printed(plain_kit, ProgressSourceStandIn(four_agent_snapshot), machine_meter)

    def test_a_source_whose_evidence_cannot_be_read_still_prints_the_snapshot(
        self,
        plain_kit: ConsoleKit,
        four_agent_snapshot: RunSnapshot,
        machine_meter: MachineMeter,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        source = EvidenceSourceStandIn(four_agent_snapshot, fail_evidence=True)
        with caplog.at_level(logging.WARNING):
            lines = printed(plain_kit, source, machine_meter)
        assert lines == printed(plain_kit, ProgressSourceStandIn(four_agent_snapshot), machine_meter)
        assert "SEProgressSourceError" in caplog.text

    def test_a_source_without_evidence_prints_the_report_unchanged(
        self,
        plain_kit: ConsoleKit,
        four_agent_snapshot: RunSnapshot,
        machine_meter: MachineMeter,
        listed_clock: Clock,
    ) -> None:
        source = ProgressSourceStandIn(four_agent_snapshot)
        build(plain_kit, source, machine_meter, listed_clock([0])).report_now()
        lines = plain_kit.out.getvalue().splitlines()
        assert source.evidence() is None
        assert lines[0] == "T5.05 Progress   wave 1 of 3   run 00:01:05   report 1"
        for number in range(1, 5):
            badge = "[>] running" if number % 2 else "[..] waiting"
            assert f"{badge} doing-work-{number}" in agent_line(lines, f"K0{number}")
