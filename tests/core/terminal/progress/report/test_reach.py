from __future__ import annotations

from typing import Callable, Optional

import pytest

from hscaffold.core.terminal.progress.report import ProgressReportPrinter
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.engine.orchestrator.reach.reach import TicketReach
from hscaffold.model.engine.orchestrator.run.progress.machine.reading.reading import MachineReading
from hscaffold.model.engine.orchestrator.run.progress.report.report import ProgressReport
from hscaffold.model.engine.orchestrator.run.progress.run.snapshot.snapshot import RunSnapshot
from tests.core.terminal.progress.conftest import ConsoleKit

KitBuilder = Callable[..., ConsoleKit]
ADDRESS = "https://github.com/demo/demo/pull/12"
HINT = "claude --from-pr 12"


class TestProgressReportPrinterReach:
    def _report(self, reach: Optional[TicketReach] = None) -> ProgressReport:
        snapshot = RunSnapshot(
            ticket_id="T5.05",
            title="Progress report",
            wave=1,
            waves=2,
            elapsed_s=12.0,
            agents=[],
            integrated=0,
            tasks=3,
        )
        return ProgressReport(
            number=1,
            snapshot=snapshot,
            machine=MachineReading(cpu_percent=10.0, memory_used_bytes=1, memory_total_bytes=2),
            limits=OrchestratorConfig(),
            reach=reach,
        )

    @pytest.mark.parametrize(
        ("address", "hint", "expected"),
        [
            (None, None, "Reach: T5.05 · call tickets-run T5.05"),
            (ADDRESS, None, f"Reach: T5.05 · {ADDRESS} · call tickets-run T5.05"),
            (None, HINT, f"Reach: T5.05 · call tickets-run T5.05 · {HINT}"),
            (ADDRESS, HINT, f"Reach: T5.05 · {ADDRESS} · call tickets-run T5.05 · {HINT}"),
        ],
        ids=["ticket-only", "address", "hint", "address-and-hint"],
    )
    def test_a_reach_adds_one_line_after_the_machine_line(
        self, make_console: KitBuilder, address: Optional[str], hint: Optional[str], expected: str
    ) -> None:
        printer = ProgressReportPrinter(make_console(columns=200).console)
        reach = TicketReach(ticket="T5.05", address=address, skill="tickets-run", hint=hint)

        assert printer.lines(self._report(reach)) == [*printer.lines(self._report()), expected]

    def test_a_report_without_a_reach_ends_with_the_machine_line(self, make_console: KitBuilder) -> None:
        printer = ProgressReportPrinter(make_console(columns=200).console)

        lines = printer.lines(self._report())

        assert lines[-1].startswith("Agents ")
        assert not any(line.startswith("Reach:") for line in lines)

    def test_the_printed_block_ends_with_the_reach_line(self, make_console: KitBuilder) -> None:
        kit = make_console(columns=200)
        reach = TicketReach(ticket="T5.05", skill="tickets-run")

        ProgressReportPrinter(kit.console).print_report(self._report(reach))

        assert kit.out.getvalue().splitlines()[-1] == "Reach: T5.05 · call tickets-run T5.05"
