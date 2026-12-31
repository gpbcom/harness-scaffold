from __future__ import annotations

import json
import subprocess
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Union

from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.model.engine.orchestrator.run.journal.call.call import CallRecord
from hscaffold.model.module.ticket.timing.call.call import AgentCall
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.start.rule.done.done import DoneTickets
from hscaffold.module.ticket.timing.timing import TicketTimings

BRANCH = "develop"
PHASES = Path("docs/specs/00-vision/roadmap/phases")
START = datetime(2026, 1, 1, 10, 0, 0, tzinfo=UTC)


def a_roadmap(root: Path, tickets: List[str]) -> None:
    """Write a roadmap whose phase pages hold the given tickets, a page per phase."""
    phases = root / PHASES
    (phases / "gantt").mkdir(parents=True, exist_ok=True)
    graph: Dict[str, Dict[str, Union[List[str], str]]] = {}
    for number in sorted({ticket.split(".")[0][1:] for ticket in tickets}):
        rows = "".join(
            f"| {ticket} Sample ticket {ticket} | Delivers a sample. | `src/sample/` | It passes. |\n"
            for ticket in tickets
            if ticket.split(".")[0] == f"T{number}"
        )
        page = (
            f"# P{number}: Sample\n\n"
            '## <a id="epics"></a>Epics\n\n'
            "| ID | Epic | Delivers | Where | Tickets | Parallel tasks for the agents |\n"
            "| --- | --- | --- | --- | --- | --- |\n"
            f"| E{number}.1 | Sample epic | A sample | `src/sample/` | 1: T{number}.01 | One |\n\n"
            '### <a id="s01"></a>S01: Sample\n\n'
            "| Ticket | Delivers | Where | Done when |\n"
            "| --- | --- | --- | --- |\n" + rows
        )
        (phases / f"0{number}-p{number}-sample.md").write_text(page, encoding="utf-8")
    for ticket in tickets:
        graph[ticket] = {"deps": [], "sprint": "S01"}
    (phases / "gantt" / "ticket-graph.json").write_text(json.dumps({"tickets": graph}), encoding="utf-8")


def a_call(
    call_id: str,
    agent: str = "implementer",
    seconds: int = 60,
    tokens: Optional[Dict[str, int]] = None,
    offset_s: int = 0,
) -> AgentCall:
    """Build one agent call of whole seconds."""
    started = START + timedelta(seconds=offset_s)
    return AgentCall.model_validate(
        {
            "call-id": call_id,
            "task": "K01",
            "agent": agent,
            "started": started,
            "ended": started + timedelta(seconds=seconds),
            "tokens": tokens,
        }
    )


def a_record(
    number: int = 1,
    kind: str = "reviewer",
    ticket: Optional[str] = "T5.01",
    seconds: float = 60,
    tokens: Optional[Dict[str, int]] = None,
    cost: Optional[float] = None,
    offset_s: int = 0,
) -> CallRecord:
    """Build one journal line, its call id made from ``number``."""
    started = START + timedelta(seconds=offset_s)
    return CallRecord.model_validate(
        {
            "call": f"{number:032x}",
            "kind": kind,
            "task": "K01",
            "ticket": ticket,
            "tool": "claude-code",
            "started": started,
            "ended": started + timedelta(seconds=seconds),
            "attempts": 1,
            "waited-s": 0.0,
            "status": "done",
            "tokens": tokens,
            "cost": cost,
        }
    )


def a_journal(root: Path, home: Path, records: List[CallRecord]) -> CallJournal:
    """Append the records to the journal of a project, after ``a_done`` made its Git folder."""
    journal = CallJournal(root, home=home)
    for record in records:
        journal.append(record)
    return journal


def a_ticket_folder(root: Path, ticket: str) -> Path:
    """Create a ticket's folder with an empty PROGRESS.md and give it."""
    folder = root / "docs" / "tickets" / ticket
    TicketProgressFile(folder).create()
    return folder


def with_timings(root: Path, ticket: str, calls: List[AgentCall], events: Optional[List[str]] = None) -> Path:
    """Write the timings and the events of a ticket in its PROGRESS.md."""
    folder = a_ticket_folder(root, ticket)
    timings = TicketTimings(folder)
    for call in calls:
        timings.record(call)
    progress = TicketProgressFile(folder)
    for event in events or []:
        progress.add_event(event, START)
    return folder


def a_done(root: Path, merged: List[str]) -> DoneTickets:
    """Give a ``DoneTickets`` on a real repository whose branch holds one commit per merged ticket."""
    root.mkdir(parents=True, exist_ok=True)
    for arguments in (
        ["init", "-q", "-b", BRANCH],
        ["config", "user.email", "test@example.com"],
        ["config", "user.name", "Test"],
    ):
        subprocess.run(["git", *arguments], cwd=root, check=True, capture_output=True)
    for ticket in merged:
        subprocess.run(
            ["git", "commit", "-q", "--allow-empty", "-m", f"{ticket}: sample"],
            cwd=root,
            check=True,
            capture_output=True,
        )
    return DoneTickets(root, BRANCH)
