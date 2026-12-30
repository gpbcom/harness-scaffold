from __future__ import annotations

import re
from typing import Callable, Dict, List, Optional

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.progress.report import ProgressReportPrinter
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.engine.orchestrator.run.progress.agent.line.enums import AgentLineState
from hscaffold.model.engine.orchestrator.run.progress.agent.line.line import ProgressAgentLine
from hscaffold.model.engine.orchestrator.run.progress.machine.reading.reading import MachineReading
from hscaffold.model.engine.orchestrator.run.progress.report.report import ProgressReport
from hscaffold.model.engine.orchestrator.run.progress.run.snapshot.snapshot import RunSnapshot
from tests.core.terminal.progress.conftest import ConsoleKit

KitBuilder = Callable[..., ConsoleKit]
GIB = 1073741824
NEW_STATE_KINDS = [
    ("capped", LineKind.REFUSED),
    ("deadlocked", LineKind.FAILED),
    ("failed", LineKind.FAILED),
    ("silent", LineKind.WARNING),
    ("stopped", LineKind.SKIPPED),
]


def an_agent(
    task_id: str = "K01",
    state: AgentLineState = AgentLineState.RUNNING,
    doing: str = "writing the tests",
    tokens: Optional[int] = 41300,
) -> ProgressAgentLine:
    return ProgressAgentLine(
        task_id=task_id,
        agent="worker",
        tier="sonnet",
        state=state,
        doing=doing,
        result="3 files",
        tokens=tokens,
    )


def four_agents() -> List[ProgressAgentLine]:
    return [
        an_agent("K01"),
        an_agent("K02"),
        an_agent("K03"),
        an_agent("K04", state=AgentLineState.WAITING, doing="waiting for K01"),
    ]


def a_report(
    agents: Optional[List[ProgressAgentLine]] = None,
    elapsed_s: Optional[float] = 872.4,
    with_snapshot: bool = True,
    machine: Optional[MachineReading] = None,
) -> ProgressReport:
    snapshot = (
        RunSnapshot(
            ticket_id="T5.05",
            title="Progress report",
            wave=2,
            waves=3,
            elapsed_s=elapsed_s,
            agents=four_agents() if agents is None else agents,
            integrated=4,
            tasks=9,
        )
        if with_snapshot
        else None
    )
    reading = machine or MachineReading(cpu_percent=62.0, memory_used_bytes=int(9.1 * GIB), memory_total_bytes=16 * GIB)
    return ProgressReport(number=7, snapshot=snapshot, machine=reading, limits=OrchestratorConfig())


def a_temp_reading(
    free_inodes: Optional[int] = 400000,
    total_inodes: Optional[int] = 1000000,
    free_bytes: Optional[int] = int(12.5 * GIB),
    total_bytes: Optional[int] = 100 * GIB,
) -> MachineReading:
    return MachineReading(
        cpu_percent=62.0,
        memory_used_bytes=int(9.1 * GIB),
        memory_total_bytes=16 * GIB,
        temp_free_inodes=free_inodes,
        temp_total_inodes=total_inodes,
        temp_free_bytes=free_bytes,
        temp_total_bytes=total_bytes,
    )


def machine_line(make_console: KitBuilder, reading: MachineReading, tty: bool = False) -> str:
    console, out = make_console(tty=tty, columns=200)
    ProgressReportPrinter(console).print_report(a_report(machine=reading))
    return re.sub("\x1b\\[[0-9;]*m", "", out.getvalue()).splitlines()[-1]


def plain_text(make_console: KitBuilder, report: ProgressReport, columns: Optional[int] = None) -> str:
    console, out = make_console(tty=False, columns=columns)
    ProgressReportPrinter(console).print_report(report)
    return out.getvalue()


def a_report_marked(stopped: bool) -> ProgressReport:
    report = a_report()
    assert report.snapshot is not None
    snapshot = RunSnapshot.model_validate({**report.snapshot.model_dump(), "stopped": stopped})
    return ProgressReport(number=report.number, snapshot=snapshot, machine=report.machine, limits=report.limits)


class TestProgressReportPrinter:
    def test_four_agents_print_four_agent_lines(self, make_console: KitBuilder) -> None:
        text = plain_text(make_console, a_report())
        agent_lines = [line for line in text.splitlines() if line.lstrip().startswith("K0")]
        assert len(agent_lines) == 4

    def test_an_agent_line_holds_every_column(self, make_console: KitBuilder) -> None:
        text = plain_text(make_console, a_report(), columns=120)
        line = next(line for line in text.splitlines() if line.startswith("K01"))
        for part in ("K01", "worker", "sonnet", "[>] running", "writing the tests", "3 files", "41k"):
            assert part in line

    @pytest.mark.parametrize(
        "expected",
        ["wave 2 of 3", "run 00:14:32", "report 7", "T5.05 Progress report"],
    )
    def test_the_header_holds_the_run_facts(self, make_console: KitBuilder, expected: str) -> None:
        header = plain_text(make_console, a_report()).splitlines()[0]
        assert expected in header

    @pytest.mark.parametrize(
        "expected",
        ["Agents 3 of 8", "CPU 62% of 85%", "RAM 9.1 of 16.0 GB (limit 80%)", "Integrated 4 of 9 tasks"],
    )
    def test_the_machine_line_holds_the_figures_against_their_limits(
        self, make_console: KitBuilder, expected: str
    ) -> None:
        text = plain_text(make_console, a_report())
        assert expected in text.splitlines()[-1]

    def test_the_machine_line_parts_are_joined_by_three_spaces(self, make_console: KitBuilder) -> None:
        last = plain_text(make_console, a_report()).splitlines()[-1]
        assert "Agents 3 of 8   CPU 62% of 85%   RAM" in last

    @pytest.mark.parametrize(("tty", "no_color"), [(False, False), (True, True)])
    def test_plain_output_has_no_escape_no_return_and_ascii_markers(
        self, make_console: KitBuilder, tty: bool, no_color: bool
    ) -> None:
        console, out = make_console(tty=tty, no_color=no_color)
        ProgressReportPrinter(console).print_report(a_report())
        text = out.getvalue()
        assert "\x1b" not in text
        assert "\r" not in text
        assert "[>] running" in text
        assert "[..] waiting" in text
        assert "-" * 20 in text
        assert "─" not in text
        assert text.isascii()

    def test_rich_output_holds_the_theme_icons_and_colour_codes(self, make_console: KitBuilder) -> None:
        console, out = make_console(tty=True, columns=120)
        ProgressReportPrinter(console).print_report(a_report())
        text = out.getvalue()
        assert "\x1b[" in text
        assert console.theme.badge(LineKind.RUNNING, False) in text
        assert "─" in text

    def test_rich_output_holds_the_same_facts_as_plain(self, make_console: KitBuilder) -> None:
        console, out = make_console(tty=True, columns=120)
        ProgressReportPrinter(console).print_report(a_report())
        text = out.getvalue()
        for fact in ("wave 2 of 3", "run 00:14:32", "report 7", "Agents 3 of 8", "CPU 62% of 85%", "41k"):
            assert fact in text

    def test_a_rich_report_never_moves_the_cursor(self, make_console: KitBuilder) -> None:
        console, out = make_console(tty=True, columns=120)
        ProgressReportPrinter(console).print_report(a_report())
        assert "\r" not in out.getvalue()

    def test_an_unknown_reading_prints_not_known_with_the_limits(self, make_console: KitBuilder) -> None:
        text = plain_text(make_console, a_report(machine=MachineReading()))
        assert "CPU not known (limit 85%)" in text
        assert "RAM not known (limit 80%)" in text

    @pytest.mark.parametrize(("tokens", "expected"), [(None, "not known"), (41300, "41k"), (900, "900")])
    def test_tokens_are_shortened_or_not_known(
        self, make_console: KitBuilder, tokens: Optional[int], expected: str
    ) -> None:
        text = plain_text(make_console, a_report(agents=[an_agent(tokens=tokens)]), columns=120)
        line = next(line for line in text.splitlines() if line.startswith("K01"))
        assert line.rstrip().endswith(expected)

    def test_an_unknown_elapsed_time_prints_run_not_known(self, make_console: KitBuilder) -> None:
        header = plain_text(make_console, a_report(elapsed_s=None)).splitlines()[0]
        assert "run not known" in header

    def test_without_a_snapshot_the_report_still_prints(self, make_console: KitBuilder) -> None:
        text = plain_text(make_console, a_report(with_snapshot=False))
        lines = text.splitlines()
        assert lines[0] == "Run not known: the journal could not be read.   report 7"
        assert "Agents not known of 8" in lines[-1]
        assert "Integrated not known" in lines[-1]

    def test_a_snapshot_with_no_agent_prints_that_none_is_running(self, make_console: KitBuilder) -> None:
        text = plain_text(make_console, a_report(agents=[]))
        assert "No agent is running." in text

    def test_a_narrow_terminal_leaves_out_the_tier_and_tokens_columns(self, make_console: KitBuilder) -> None:
        text = plain_text(make_console, a_report(), columns=79)
        assert "Tier" not in text
        assert "Tokens" not in text
        assert "sonnet" not in text

    def test_a_wide_terminal_keeps_the_tier_and_tokens_columns(self, make_console: KitBuilder) -> None:
        text = plain_text(make_console, a_report(), columns=120)
        assert "Tier" in text
        assert "Tokens" in text
        assert "sonnet" in text

    def test_a_doing_text_is_cut_to_thirty_four_characters(self, make_console: KitBuilder) -> None:
        doing = "d" * 50
        text = plain_text(make_console, a_report(agents=[an_agent(doing=doing)]), columns=120)
        assert "d" * 34 in text
        assert "d" * 35 not in text

    def test_lines_give_the_same_text_as_the_plain_print(self, make_console: KitBuilder) -> None:
        console, out = make_console(tty=False)
        printer = ProgressReportPrinter(console)
        report = a_report()
        printer.print_report(report)
        assert out.getvalue().splitlines() == printer.lines(report)

    def test_the_rule_is_at_most_one_hundred_columns_wide(self, make_console: KitBuilder) -> None:
        lines = ProgressReportPrinter(make_console(columns=200).console).lines(a_report())
        assert lines[1] == "-" * 100

    def test_the_printer_stores_its_console(self, make_console: KitBuilder) -> None:
        console: TerminalConsole = make_console().console
        assert ProgressReportPrinter(console).console is console

    @pytest.mark.parametrize(("state", "kind"), NEW_STATE_KINDS)
    def test_a_new_state_prints_its_badge_beside_the_doing_text_in_plain_mode(
        self, make_console: KitBuilder, state: str, kind: LineKind
    ) -> None:
        console, out = make_console(tty=False, columns=120)
        ProgressReportPrinter(console).print_report(a_report(agents=[an_agent(state=AgentLineState(state))]))
        line = next(line for line in out.getvalue().splitlines() if line.startswith("K01"))
        assert f"{console.theme.badge(kind, True)} writing the tests" in line

    @pytest.mark.parametrize(("state", "kind"), NEW_STATE_KINDS)
    def test_a_new_state_prints_its_badge_beside_the_doing_text_in_rich_mode(
        self, make_console: KitBuilder, state: str, kind: LineKind
    ) -> None:
        console, out = make_console(tty=True, columns=120)
        ProgressReportPrinter(console).print_report(a_report(agents=[an_agent(state=AgentLineState(state))]))
        text = re.sub("\x1b\\[[0-9;]*m", "", out.getvalue())
        assert f"{console.theme.badge(kind, False)} writing the tests" in text

    def test_a_stopped_run_ends_its_header_with_stopped(self, make_console: KitBuilder) -> None:
        header = plain_text(make_console, a_report_marked(stopped=True)).splitlines()[0]
        assert header.endswith("report 7   stopped")

    def test_a_run_that_is_not_stopped_keeps_its_header(self, make_console: KitBuilder) -> None:
        header = plain_text(make_console, a_report_marked(stopped=False)).splitlines()[0]
        assert header == plain_text(make_console, a_report()).splitlines()[0]
        assert header.endswith("report 7")

    def test_the_temporary_folder_figures_stand_between_the_ram_and_the_integrated_tasks(
        self, make_console: KitBuilder
    ) -> None:
        line = machine_line(make_console, a_temp_reading())
        assert (
            "(limit 80%)   Temp inodes 40.0% free (min 10%)"
            "   Temp space 12.5 of 100.0 GB free (min 10%)   Integrated 4 of 9 tasks"
        ) in line

    @pytest.mark.parametrize("tty", [False, True])
    @pytest.mark.parametrize(
        ("reading", "low_part", "other_part"),
        [
            (
                {"free_inodes": 50000},
                "Temp inodes 5.0% free (min 10%)",
                "Temp space 12.5 of 100.0 GB free (min 10%)",
            ),
            (
                {"free_bytes": 5 * GIB},
                "Temp space 5.0 of 100.0 GB free (min 10%)",
                "Temp inodes 40.0% free (min 10%)",
            ),
        ],
        ids=["inodes", "space"],
    )
    def test_a_temporary_folder_figure_below_its_threshold_starts_with_the_warning_badge(
        self, make_console: KitBuilder, tty: bool, reading: Dict[str, int], low_part: str, other_part: str
    ) -> None:
        badge = make_console(tty=tty).console.theme.badge(LineKind.WARNING, not tty)
        line = machine_line(make_console, a_temp_reading(**reading), tty=tty)
        assert f"   {badge} {low_part}   " in line
        assert f"   {other_part}   " in line
        assert line.count(badge) == 1

    @pytest.mark.parametrize("tty", [False, True])
    def test_a_temporary_folder_figure_at_its_threshold_has_no_badge(self, make_console: KitBuilder, tty: bool) -> None:
        badge = make_console(tty=tty).console.theme.badge(LineKind.WARNING, not tty)
        line = machine_line(make_console, a_temp_reading(free_inodes=100000, free_bytes=10 * GIB), tty=tty)
        assert "   Temp inodes 10.0% free (min 10%)   Temp space 10.0 of 100.0 GB free (min 10%)   " in line
        assert badge not in line

    @pytest.mark.parametrize("tty", [False, True])
    def test_unknown_temporary_folder_figures_print_not_known_with_the_thresholds(
        self, make_console: KitBuilder, tty: bool
    ) -> None:
        line = machine_line(make_console, MachineReading(), tty=tty)
        assert "   Temp inodes not known (min 10%)   Temp space not known (min 10%)   Integrated 4 of 9 tasks" in line

    @pytest.mark.parametrize(
        "reading", [{"free_bytes": None}, {"total_bytes": None}], ids=["no-free-bytes", "no-total-bytes"]
    )
    def test_the_temporary_space_is_not_known_when_one_of_its_figures_is_missing(
        self, make_console: KitBuilder, reading: Dict[str, None]
    ) -> None:
        line = machine_line(make_console, a_temp_reading(**reading))
        assert "   Temp inodes 40.0% free (min 10%)   Temp space not known (min 10%)   " in line

    def test_a_plain_report_with_low_temporary_figures_holds_no_escape_code(self, make_console: KitBuilder) -> None:
        reading = a_temp_reading(free_inodes=50000, free_bytes=5 * GIB)
        text = plain_text(make_console, a_report(machine=reading))
        assert "Temp inodes 5.0% free" in text
        assert "\x1b" not in text
        assert "\r" not in text
        assert text.isascii()
