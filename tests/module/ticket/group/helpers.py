from __future__ import annotations

# Standard library imports
import json
import re
from pathlib import Path
from typing import Dict, List, Optional

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from tests.module.ticket.run.helpers import a_config, a_task, git

PHASES = "docs/specs/00-vision/roadmap/phases"


def _phase_of(identifier: str) -> int:
    """Read the phase number of a ticket or epic ID."""
    match = re.match(r"^[TE](\d+)\.", identifier)
    assert match, identifier
    return int(match.group(1))


def write_roadmap(root: Path, tickets: Dict[str, List[str]], epics: Optional[Dict[str, List[str]]] = None) -> None:
    """Write one phase page per phase of the ticket IDs, and the ticket graph, under ``root``.

    ``tickets`` maps each ID to its prerequisites, ``epics`` maps each epic ID to the tickets it holds.
    """
    folder = root / PHASES
    (folder / "gantt").mkdir(parents=True, exist_ok=True)
    epics = epics if epics is not None else {}
    for phase in sorted({_phase_of(identifier) for identifier in tickets}):
        lines = [
            f"# 🛣️ P{phase}: Phase {phase}",
            "",
            "## Epics",
            "",
            "| ID | Epic | Delivers | Where | Tickets | Parallel |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
        for epic, members in sorted(epics.items()):
            if _phase_of(epic) == phase:
                lines.append(f"| {epic} | Epic {epic} | Delivers | `src/` | {', '.join(members)} | Many |")
        lines += [
            "",
            '### <a id="s1"></a>S1: the sprint',
            "",
            "| Ticket | Delivers | Where | Done when |",
            "| --- | --- | --- | --- |",
        ]
        for identifier in sorted(tickets):
            if _phase_of(identifier) == phase:
                lines.append(f"| {identifier} Title of {identifier} | Delivers | `src/` | Done |")
        lines.append("")
        (folder / f"{phase:02d}-p{phase}-phase.md").write_text("\n".join(lines), encoding="utf-8")
    graph = {"tickets": {identifier: {"deps": list(deps)} for identifier, deps in tickets.items()}}
    (folder / "gantt" / "ticket-graph.json").write_text(json.dumps(graph), encoding="utf-8")


def init_repository(root: Path) -> None:
    """Make ``root`` a Git repository on ``develop`` holding ``harness.yaml``, with a first commit."""
    git(root, "init", "-b", "develop")
    HarnessConfigFile().write(a_config(), root / "harness.yaml")
    git(root, "add", "-A")
    commit(root, "Initial commit")


def commit(root: Path, subject: str) -> None:
    """Make one empty-or-not commit with ``subject``, whoever the machine's Git user is."""
    git(
        root,
        "-c",
        "user.name=Tester",
        "-c",
        "user.email=tester@example.com",
        "-c",
        "commit.gpgsign=false",
        "commit",
        "--allow-empty",
        "-m",
        subject,
    )


def merge_ticket(root: Path, ticket_id: str) -> None:
    """Record the ticket as merged: an empty commit ``<ID>: merged`` on ``develop``."""
    commit(root, f"{ticket_id}: merged")


def write_plan(root: Path, ticket_id: str, files: List[str], approved: bool = True) -> TicketPlanFile:
    """Write the plan of one task listing ``files`` under ``docs/tickets/<ID>/``, approved unless told otherwise."""
    plan = TicketPlanFile(root / "docs" / "tickets" / ticket_id)
    plan.write("Sample", [a_task("K01", files=list(files))])
    if approved:
        text = plan.path.read_text(encoding="utf-8")
        plan.path.write_text(text.replace(TicketPlanFile.AWAITING, TicketPlanFile.APPROVED, 1), encoding="utf-8")
    return plan


def approve_push(plan: TicketPlanFile) -> None:
    """Add the push line ``**Push:** 🟢 Approved`` under the status line of the plan: the ticket is finished."""
    text = plan.path.read_text(encoding="utf-8")
    status = text.split("\n", 1)[0]
    plan.path.write_text(
        text.replace(status, f"{status}\n{TicketPlanFile.PUSH_PREFIX} 🟢 Approved", 1), encoding="utf-8"
    )


def ids(rows: List[RoadmapTicketRow]) -> List[str]:
    """List the IDs of the rows, in their order."""
    return [row.id for row in rows]
