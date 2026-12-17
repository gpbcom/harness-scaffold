from __future__ import annotations

import io
from typing import Callable, List, NamedTuple, Tuple

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.engine.orchestrator.limit.machine.meter import MachineMeter
from hscaffold.model.engine.orchestrator.run.progress.agent.line.enums import AgentLineState
from hscaffold.model.engine.orchestrator.run.progress.agent.line.line import ProgressAgentLine
from hscaffold.model.engine.orchestrator.run.progress.run.snapshot.snapshot import RunSnapshot


class ConsoleKit(NamedTuple):
    console: TerminalConsole
    out: io.StringIO


def _kit(monkeypatch: pytest.MonkeyPatch, tty: bool, no_color: bool) -> ConsoleKit:
    environment = {"TERM": "xterm-256color"}
    if no_color:
        environment["NO_COLOR"] = "1"
    out = io.StringIO()
    stdin = io.StringIO()
    if tty:
        monkeypatch.setattr(out, "isatty", lambda: True)
        monkeypatch.setattr(stdin, "isatty", lambda: True)
    probe = ModeProbe(environment=environment, stdout=out, stdin=stdin)
    return ConsoleKit(TerminalConsole(probe), out)


@pytest.fixture
def plain_kit(monkeypatch: pytest.MonkeyPatch) -> ConsoleKit:
    return _kit(monkeypatch, tty=False, no_color=False)


@pytest.fixture
def no_color_kit(monkeypatch: pytest.MonkeyPatch) -> ConsoleKit:
    return _kit(monkeypatch, tty=True, no_color=True)


@pytest.fixture
def listed_clock() -> Callable[[List[float]], Callable[[], float]]:
    def build(times: List[float]) -> Callable[[], float]:
        remaining = list(times)

        def clock() -> float:
            return remaining.pop(0) if len(remaining) > 1 else remaining[0]

        return clock

    return build


@pytest.fixture
def four_agent_snapshot() -> RunSnapshot:
    agents = [
        ProgressAgentLine(
            task_id=f"K0{number}",
            agent="coder",
            tier="sonnet",
            state=AgentLineState.RUNNING if number % 2 else AgentLineState.WAITING,
            doing=f"doing-work-{number}",
            result="pending" if number % 2 else "-",
            tokens=900 + number if number != 4 else None,
        )
        for number in range(1, 5)
    ]
    return RunSnapshot(
        ticket_id="T5.05", title="Progress", wave=1, waves=3, elapsed_s=65.0, agents=agents, integrated=1, tasks=8
    )


@pytest.fixture
def machine_meter() -> MachineMeter:
    return MachineMeter(cpu_reader=lambda: 37.0, memory_reader=lambda: (4_000_000_000, 16_000_000_000))


@pytest.fixture
def failing_cpu_meter() -> MachineMeter:
    def broken() -> float:
        raise OSError("no cpu")

    return MachineMeter(cpu_reader=broken, memory_reader=lambda: (4_000_000_000, 16_000_000_000))


@pytest.fixture
def memory_pair() -> Tuple[int, int]:
    return (4_000_000_000, 16_000_000_000)
