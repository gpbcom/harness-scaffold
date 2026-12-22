from __future__ import annotations

# Standard library imports
import io
from pathlib import Path
from typing import Dict, List, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.push.approval.gate import PushApprovalGate
from tests.module.ticket.run.helpers import TICKET, a_task, write_approved_plan


def a_console(agent: bool = False, stdout: Optional[io.StringIO] = None) -> TerminalConsole:
    """Build a plain console, whose process is started for an agent when ``agent`` is true."""
    environment = {"NO_COLOR": "1"}
    if agent:
        environment["HSCAFFOLD_AGENT"] = "1"
    probe = ModeProbe(
        environment=environment, stdout=stdout if stdout else io.StringIO(), stdin=io.StringIO(""), non_interactive=True
    )
    return TerminalConsole(probe=probe)


def a_gate(root: Path, agent: bool = False) -> PushApprovalGate:
    """Build the gate on ``root``, its process started for an agent when ``agent`` is true."""
    return PushApprovalGate(root, console=a_console(agent))


def a_plan(root: Path) -> TicketPlanFile:
    """Write harness.yaml and an approved plan of two tasks under ``root``."""
    return write_approved_plan(root, [a_task("K01"), a_task("K02", depends_on=["K01"])])


def write_push_line(plan: TicketPlanFile, approved: bool) -> None:
    """Write the Push line of the plan, approved or awaiting the code review."""
    plan.write_push(plan.push_approved_line() if approved else plan.push_awaiting_line())


def events(root: Path, text: str) -> List[str]:
    """List the events of the ticket's PROGRESS.md that hold ``text``."""
    progress = TicketProgressFile(root / "docs" / "tickets" / TICKET)
    return [event for event in progress.events() if text in event]


def snapshot(root: Path) -> Dict[str, bytes]:
    """Read every file under ``root``."""
    return {str(path): path.read_bytes() for path in sorted(root.rglob("*")) if path.is_file()}
