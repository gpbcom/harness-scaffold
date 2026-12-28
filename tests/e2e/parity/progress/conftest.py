from __future__ import annotations

import io
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Callable, ClassVar, List, Optional, Set

import pytest
import typer
from typer.core import TyperGroup

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.engine.orchestrator.limit.machine.meter import MachineMeter
from hscaffold.model.module.ticket.timing.call.call import AgentCall
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter
from tests.module.rule.efficiency.fact.helpers import a_call, a_done, a_roadmap, with_timings
from tests.module.rule.efficiency.writing.helpers import a_console


@pytest.fixture
def plain_console() -> TerminalConsole:
    return a_console()[0]


@pytest.fixture
def machine_meter() -> MachineMeter:
    return MachineMeter(cpu_reader=lambda: 37.0, memory_reader=lambda: (4_000_000_000, 16_000_000_000))


@pytest.fixture
def command_options() -> List[Set[str]]:
    """Give the option names of each command of the real ``hscaffold`` application, its groups walked."""
    found: List[Set[str]] = []
    pending = [typer.main.get_command(HscaffoldCommand().application())]
    while pending:
        command = pending.pop()
        if isinstance(command, TyperGroup):
            pending.extend(command.commands.values())
        else:
            found.append({name for parameter in command.params for name in parameter.opts})
    return found


@pytest.fixture
def phase_project(tmp_path: Path) -> Path:
    """Build a project whose phase P1 is done and timed, and whose phase P2 has one ticket left."""
    root = tmp_path / "project"
    merged = ["T1.01", "T1.02"]
    a_done(root, merged)
    a_roadmap(root, [*merged, "T2.01"])
    for ticket in merged:
        calls = [a_call(f"{ticket}-{number}", tokens={"model-a": 100}, offset_s=number * 100) for number in range(2)]
        with_timings(root, ticket, calls, [f"Finished {ticket}."])
    return root


@pytest.fixture
def console_output() -> io.StringIO:
    return io.StringIO()


@pytest.fixture
def printing_console(console_output: io.StringIO) -> TerminalConsole:
    return TerminalConsole(ModeProbe(plain=True, stdout=console_output))


@pytest.fixture
def spread_calls() -> List[AgentCall]:
    """Give two calls of one minute each, the second one starting one hour after the first."""
    start = datetime(2026, 1, 1, 10, 0, tzinfo=UTC)
    return [
        AgentCall.model_validate(
            {
                "call-id": f"c{number}",
                "task": "K01",
                "agent": "implementer",
                "started": start + timedelta(hours=number),
                "ended": start + timedelta(hours=number, seconds=60),
                "tokens": {"model-a": 10},
            }
        )
        for number in range(2)
    ]


@pytest.fixture
def started_log(tmp_path: Path) -> Path:
    return tmp_path / "started.txt"


@pytest.fixture
def anthropic_adapter(started_log: Path) -> Callable[[], StandInAiToolAdapter]:
    """Give a builder of a stand-in tool of the Anthropic provider, which writes the time it started."""

    class AnthropicStandInAdapter(StandInAiToolAdapter):
        CATALOG_PROVIDER: ClassVar[Optional[str]] = "anthropic"

    script = (
        "import time\nfrom pathlib import Path\n"
        f"Path({str(started_log)!r}).write_text(str(time.time()), encoding='utf-8')\nprint('{{}}')"
    )
    return lambda: AnthropicStandInAdapter(script=script, executable=sys.executable)
