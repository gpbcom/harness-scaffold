from __future__ import annotations

from io import StringIO
from typing import Awaitable, Callable, List, Sequence, Tuple

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.core.terminal.progress.report import ProgressReportPrinter
from hscaffold.engine.orchestrator.limit.machine.meter import MachineMeter
from hscaffold.engine.orchestrator.run.progress.progress import ProgressReporter
from hscaffold.engine.orchestrator.run.progress.source.journal.journal import JournalProgressSource


def a_console() -> Tuple[TerminalConsole, StringIO]:
    out = StringIO()
    return TerminalConsole(ModeProbe(plain=True, stdout=out)), out


def a_meter() -> MachineMeter:
    return MachineMeter(cpu_reader=lambda: 37.0, memory_reader=lambda: (4_000_000_000, 16_000_000_000))


def reporters_of(sources: Sequence[JournalProgressSource], console: TerminalConsole) -> List[ProgressReporter]:
    return [ProgressReporter(source, a_meter(), ProgressReportPrinter(console)) for source in sources]


def a_sleep(delays: List[float], limit: int = 20) -> Callable[[float], Awaitable[None]]:
    """Give a sleep that records each delay and returns at once, and raises once ``limit`` delays are recorded."""

    async def sleep(delay_s: float) -> None:
        delays.append(delay_s)
        if len(delays) >= limit:
            raise TimeoutError("The watch slept more often than the test allows.")

    return sleep


def flat(out: StringIO) -> str:
    """Give the printed text on one line, so that a wrapped message is still found."""
    return " ".join(out.getvalue().split())
