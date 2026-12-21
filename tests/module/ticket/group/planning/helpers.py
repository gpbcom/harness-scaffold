from __future__ import annotations

import io
import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from tests.module.ticket.plan.planning.helpers import SPECIFICATION
from tests.module.ticket.run.helpers import a_config, a_task, git

PHASES = "docs/specs/00-vision/roadmap/phases"


def write_roadmap(root: Path, tickets: Dict[str, List[str]]) -> None:
    """Write one phase page per phase of the IDs and the ticket graph, each ticket after its prerequisites' sprint."""
    phases: Dict[str, List[str]] = {}
    for ticket_id in tickets:
        phases.setdefault(ticket_id.split(".")[0].removeprefix("T"), []).append(ticket_id)
    folder = root / PHASES
    (folder / "gantt").mkdir(parents=True, exist_ok=True)
    for phase, ids in phases.items():
        rows = "\n".join(
            f"| {ticket_id} Sample ticket {ticket_id} | A sample, as UC-F5-01 says. | `src/sample/` | It works. |"
            for ticket_id in ids
        )
        page = (
            f"# 🛣️ P{phase}: Sample {phase}\n\n"
            "| Epic | Name | Goal | Sprints | Tickets | Done when |\n"
            "| --- | --- | --- | --- | --- | --- |\n"
            f"| E{phase}.1 | Sample epic | A goal. | S1 | {ids[0]} to {ids[-1]} | It works. |\n\n"
            '### <a id="s1"></a>S1: Sample\n\n'
            "| Ticket | Delivers | Where | Done when |\n"
            "| --- | --- | --- | --- |\n"
            f"{rows}\n"
        )
        (folder / f"0{phase}-p{phase}-sample.md").write_text(page, encoding="utf-8")
    graph = {"tickets": {ticket_id: {"deps": list(deps)} for ticket_id, deps in tickets.items()}}
    (folder / "gantt" / "ticket-graph.json").write_text(json.dumps(graph), encoding="utf-8")
    specification = root / SPECIFICATION
    specification.parent.mkdir(parents=True, exist_ok=True)
    specification.write_text("# 📝 UC-F5-01 Sample use case\n\nA sample.\n", encoding="utf-8")


def init_repository(root: Path, tickets: Dict[str, List[str]]) -> None:
    """Make ``root`` a Git repository on ``develop`` that holds ``harness.yaml`` and the sample roadmap."""
    root.mkdir(parents=True, exist_ok=True)
    git(root, "init", "-b", "develop")
    git(root, "config", "user.email", "test@example.com")
    git(root, "config", "user.name", "Test")
    git(root, "config", "commit.gpgsign", "false")
    HarnessConfigFile().write(a_config(), root / "harness.yaml")
    write_roadmap(root, tickets)
    git(root, "add", "-A")
    git(root, "commit", "-m", "Start")


def merge_ticket(root: Path, ticket_id: str) -> None:
    """Merge a ticket, as an empty commit ``<ID>: merged`` on ``develop``."""
    git(root, "commit", "--allow-empty", "-m", f"{ticket_id}: merged")


def write_plan(
    root: Path, ticket_id: str, approved: bool = False, brief: Optional[str] = None, stale: bool = False
) -> TicketPlanFile:
    """Write the plan of one task of a ticket, awaiting approval unless told otherwise.

    ``stale`` changes the json block after the view was written, so that the view is no longer its block's.
    """
    plan = TicketPlanFile(root / "docs" / "tickets" / ticket_id)
    plan.write("Sample", [a_task("K01", brief=brief if brief is not None else "Do the work of K01.")])
    text = plan.path.read_text(encoding="utf-8")
    if approved:
        text = text.replace(TicketPlanFile.AWAITING, TicketPlanFile.APPROVED, 1)
    if stale:
        head, marker, tail = text.partition("```json")
        text = head + marker + tail.replace("Do the work of K01.", "Do something else.", 1)
    plan.path.write_text(text, encoding="utf-8")
    return plan


def a_console(answers: str = "") -> Tuple[TerminalConsole, io.StringIO]:
    """Build a plain console that reads ``answers`` as its input and prints on a string."""
    stream = io.StringIO()
    return TerminalConsole(ModeProbe(plain=True, stdout=stream, stdin=io.StringIO(answers))), stream


def snapshot(root: Path) -> Dict[str, bytes]:
    """Read every file below ``root`` but the Git folder."""
    return {
        str(path): path.read_bytes()
        for path in sorted(root.rglob("*"))
        if path.is_file() and ".git" not in path.relative_to(root).parts
    }
