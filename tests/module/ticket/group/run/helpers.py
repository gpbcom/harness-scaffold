from __future__ import annotations

# Standard library imports
import json
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from tests.module.ticket.run.helpers import a_config, a_task, git

PHASES_FOLDER = "docs/specs/00-vision/roadmap/phases"
SLEEP_S = 1.0


def task_of(ticket_id: str) -> str:
    """Name the one task of a ticket after its number, so that no two tickets share a task ID."""
    return "K" + ticket_id[-2:]


def write_roadmap(root: Path, prerequisites: Dict[str, List[str]]) -> None:
    """Write phase 1 of a sample roadmap: one sprint, one epic, one row per ticket, and the ticket graph."""
    folder = root / PHASES_FOLDER
    (folder / "gantt").mkdir(parents=True, exist_ok=True)
    ids = sorted(prerequisites)
    lines = [
        "# 🛣️ P1: Sample",
        "",
        "| Epic | Title | Goal | Done when | Tickets | Notes |",
        "| --- | --- | --- | --- | --- | --- |",
        f"| E1.1 | Sample epic | Goal | Done | {ids[0]} to {ids[-1]} | None |",
        "",
        '### <a id="s1"></a>S1 First sprint',
        "",
        "| Ticket | Delivers | Where | Done when |",
        "| --- | --- | --- | --- |",
    ]
    lines.extend(f"| {ticket_id} Ticket {ticket_id} | Delivers | Where | Done |" for ticket_id in ids)
    (folder / "p1.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    graph = {"tickets": {ticket_id: {"deps": deps} for ticket_id, deps in prerequisites.items()}}
    (folder / "gantt" / "ticket-graph.json").write_text(json.dumps(graph, indent=2), encoding="utf-8")


def write_plan(root: Path, ticket_id: str, files: List[str], approved: bool = True) -> PlanTask:
    """Write the plan of one ticket, with one task on ``files``, approved unless told otherwise."""
    task = a_task(task_of(ticket_id), files=files)
    plan = TicketPlanFile(root / "docs" / "tickets" / ticket_id)
    plan.write("Sample", [task])
    if approved:
        text = plan.path.read_text(encoding="utf-8")
        plan.path.write_text(text.replace(TicketPlanFile.AWAITING, TicketPlanFile.APPROVED, 1), encoding="utf-8")
    return task


def merge(root: Path, ticket_id: str) -> None:
    """Merge a ticket as an empty commit ``<ID>: merged`` on ``develop``."""
    git(root, "commit", "-q", "--allow-empty", "-m", f"{ticket_id}: merged")


def a_project(
    folder: Path,
    files: Dict[str, List[str]],
    prerequisites: Optional[Dict[str, List[str]]] = None,
    unapproved: Optional[List[str]] = None,
) -> Tuple[Path, List[PlanTask]]:
    """Build a Git repository on ``develop`` that holds the roadmap, ``harness.yaml`` and one plan per ticket.

    Args:
        folder: The folder to create the repository in.
        files: The files of each ticket's one task, by ticket ID.
        prerequisites: The prerequisites of each ticket, none when absent.
        unapproved: The tickets whose plan is left awaiting approval.

    Returns:
        The root of the repository and the task of every ticket.
    """
    root = folder / "project"
    root.mkdir(parents=True)
    for arguments in (
        ["init", "-q", "-b", "develop"],
        ["config", "user.name", "Sample Author"],
        ["config", "user.email", "sample@example.com"],
        ["config", "commit.gpgsign", "false"],
        ["config", "core.autocrlf", "false"],
    ):
        subprocess.run(["git", *arguments], cwd=root, check=True, capture_output=True)
    HarnessConfigFile().write(a_config(["python"]), root / "harness.yaml")
    (root / "README.md").write_text("# Sample\n", encoding="utf-8")
    write_roadmap(root, {ticket_id: (prerequisites or {}).get(ticket_id, []) for ticket_id in files})
    tasks = [
        write_plan(root, ticket_id, names, ticket_id not in (unapproved or [])) for ticket_id, names in files.items()
    ]
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "Initial commit")
    return root, tasks


def overlapped(timeline: List[Tuple[str, str]], first: str, second: str) -> bool:
    """Tell whether two tickets were running at one moment, as the timeline shows."""
    running: List[str] = []
    for event, ticket_id in timeline:
        if event == "start":
            running.append(ticket_id)
        elif ticket_id in running:
            running.remove(ticket_id)
        if first in running and second in running:
            return True
    return False
