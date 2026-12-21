from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import List, Optional, Sequence, Set

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.engine.orchestrator.limit.gate import LimitGate
from hscaffold.engine.orchestrator.limit.machine.meter import MachineMeter
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.model.module.ticket.start.verdict.verdict import StartVerdict
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.start.rule.done.done import DoneTickets
from hscaffold.module.ticket.start.rule.mergeable.set import MergeableFileSet
from hscaffold.module.ticket.start.rule.record.record import TicketRunRecord
from hscaffold.module.ticket.start.rule.rule import StartRule
from tests.module.ticket.run.helpers import a_config, a_limit, a_task, git

TICKET = "T1.01"
OTHER = "T1.02"
THIRD = "T1.03"


def a_repository(root: Path, languages: Optional[List[str]] = None) -> Path:
    """Build a Git repository on ``develop`` with one commit and its ``harness.yaml``."""
    root.mkdir(parents=True, exist_ok=True)
    git(root, "init", "-q", "-b", "develop")
    HarnessConfigFile().write(a_config(languages), root / "harness.yaml")
    git(
        root,
        "-c",
        "user.name=Test",
        "-c",
        "user.email=test@example.com",
        "commit",
        "-q",
        "--allow-empty",
        "-m",
        "start",
    )
    return root


def commit(root: Path, subject: str) -> None:
    """Make an empty commit with the given subject."""
    arguments = ["-c", "user.name=Test", "-c", "user.email=test@example.com", "commit", "-q", "--allow-empty"]
    git(root, *arguments, "-m", subject)


def merge(root: Path, ticket: str) -> None:
    """Mark a ticket as merged with a commit whose subject starts with its ID."""
    commit(root, f"{ticket}: merge feature/{ticket} into develop")


def write_plan(root: Path, ticket: str, files: Sequence[str], approved: bool = True, finished: bool = False) -> None:
    """Write the plan of a ticket, approved unless told otherwise, and its push approved when it is finished."""
    plan = TicketPlanFile(root / "docs" / "tickets" / ticket)
    plan.write("Sample", [a_task("K01", files=list(files))])
    text = plan.path.read_text(encoding="utf-8")
    if approved:
        text = text.replace(TicketPlanFile.AWAITING, TicketPlanFile.APPROVED, 1)
    if finished:
        text = text.replace("\n", f"\n\n{TicketPlanFile.PUSH_PREFIX} 🟢 Approved\n", 1)
    plan.path.write_text(text, encoding="utf-8")


def begin_journal(root: Path, ticket: str, integrated: bool = False) -> None:
    """Write the run journal of a ticket with one task, integrated when told so."""
    recorder = JournalRecorder(root / ".git", ticket)
    recorder.begin(["src/a.py"], [{"id": "K01", "title": "One", "brief": "Build K01."}])
    if integrated:
        recorder.task_started("K01")
        recorder.task_ended("K01", JournalTaskState.HANDED_OFF, handoff="pending/K01.patch")
        recorder.task_integrated("K01")


def start_journal(root: Path, ticket: str) -> None:
    """Write the run journal of a ticket with one task, started and running."""
    begin_journal(root, ticket)
    JournalRecorder(root / ".git", ticket).task_started("K01")


def a_row(ticket: str = TICKET, prerequisites: Optional[List[str]] = None, sprint: str = "S01") -> RoadmapTicketRow:
    """Build one roadmap row directly."""
    return RoadmapTicketRow(
        id=ticket,
        title=f"Ticket {ticket}",
        phase_title="Phase",
        phase_page="docs/specs/00-vision/roadmap/phases/p1.md",
        sprint=sprint,
        delivers="Something.",
        where="Somewhere.",
        done_when="It works.",
        prerequisites=list(prerequisites) if prerequisites is not None else [],
    )


def an_over_limit() -> LimitGate:
    """Build a gate whose meter reads 99 percent of the CPU, over the limit."""
    meter = MachineMeter(cpu_reader=lambda: 99.0, memory_reader=lambda: (100, 1000))
    return LimitGate(meter, OrchestratorConfig.model_validate({}))


def a_rule(root: Path, languages: Optional[List[str]] = None, over: bool = False) -> StartRule:
    """Build the rule with its real collaborators, the machine over its limits when told so."""
    config = a_config(languages)
    return StartRule(
        root,
        config,
        limit=an_over_limit() if over else a_limit(),
        done=DoneTickets(root, config.git.development_branch),
        mergeable=MergeableFileSet(PackSet().packs(config)),
        record=TicketRunRecord(root),
    )


def judge(
    rule: StartRule,
    row: RoadmapTicketRow,
    group: Optional[Sequence[str]] = None,
    running: Optional[Set[str]] = None,
) -> StartVerdict:
    """Run the rule's judgement of one row, the group defaulting to the row alone."""
    return asyncio.run(rule.judge(row, list(group) if group is not None else [row.id], running or set()))
