from __future__ import annotations

# Standard library imports
import re
from typing import Callable, List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.progress.report import ProgressReportPrinter
from hscaffold.engine.orchestrator.limit.machine.meter import MachineMeter
from hscaffold.engine.orchestrator.run.progress.progress import ProgressReporter
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.engine.orchestrator.run.progress.run.snapshot.snapshot import RunSnapshot
from tests.engine.orchestrator.run.progress.conftest import ConsoleKit
from tests.engine.orchestrator.run.progress.source_stand_in import ProgressSourceStandIn

Clock = Callable[[List[float]], Callable[[], float]]


def build(
    kit: ConsoleKit,
    source: ProgressSourceStandIn,
    meter: MachineMeter,
    clock: Callable[[], float],
    config: Optional[OrchestratorConfig] = None,
) -> ProgressReporter:
    return ProgressReporter(source, meter, ProgressReportPrinter(kit.console), config=config, clock=clock)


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
