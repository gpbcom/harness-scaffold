from __future__ import annotations

# Standard library imports
import io
import os
from datetime import UTC, datetime
from pathlib import Path
from typing import List, Optional, Tuple

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.engine.orchestrator.limit.machine.meter import MachineMeter
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.run.journal.event.enums import JournalEventKind
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from tests.core.git.sample_repository import SampleRepository
from tests.module.ticket.run.helpers import a_config, a_task

SETUP_AT = datetime(2026, 12, 1, 9, 0, tzinfo=UTC)
STOPPED_AT = datetime(2026, 12, 1, 10, 0, tzinfo=UTC)


def a_project(tmp_path: Path) -> Path:
    """Create a Git project whose harness.yaml has the tickets module on."""
    root = SampleRepository().create(tmp_path / "checkout")
    HarnessConfigFile().write(a_config(), root / "harness.yaml")
    return root


def ticket_folder(root: Path, ticket_id: str) -> Path:
    return root / "docs" / "tickets" / ticket_id


def a_recorder(root: Path, ticket_id: str) -> JournalRecorder:
    """Give the recorder of the ticket's journal under the Git common folder, with a fixed clock."""
    return JournalRecorder(root / ".git", ticket_id, clock=lambda: SETUP_AT)


def a_ticket(root: Path, ticket_id: str, title: Optional[str], task_ids: Optional[List[str]] = None) -> List[PlanTask]:
    """Write the TICKET.md, unless ``title`` is ``None``, and the approved PLAN.md of a ticket."""
    folder = ticket_folder(root, ticket_id)
    folder.mkdir(parents=True, exist_ok=True)
    if title is not None:
        (folder / "TICKET.md").write_text(f"# {ticket_id}: {title}\n", encoding="utf-8")
    tasks = [a_task(task_id) for task_id in (task_ids if task_ids else ["K01"])]
    plan = TicketPlanFile(folder)
    plan.write("Sample", tasks)
    text = plan.path.read_text(encoding="utf-8")
    plan.path.write_text(text.replace(plan.awaiting_line(), plan.approved_line(), 1), encoding="utf-8")
    return tasks


def a_live_run(root: Path, ticket_id: str, tasks: List[PlanTask]) -> JournalRecorder:
    """Begin the journal of a run launched by this process, with every task running."""
    recorder = a_recorder(root, ticket_id)
    recorder.begin(
        [file for task in tasks for file in task.files],
        [task.model_dump(mode="json", by_alias=True) for task in tasks],
    )
    recorder.record_event(JournalEventKind.LAUNCH, by="engine", pid=os.getpid())
    for task in tasks:
        recorder.task_started(task.id)
    return recorder


def end_run(recorder: JournalRecorder, state: JournalTaskState = JournalTaskState.HANDED_OFF) -> None:
    """End every running task of the journal, then record the end of the run."""
    journal = recorder.journal()
    assert journal is not None
    for task in journal.tasks:
        if state == JournalTaskState.HANDED_OFF:
            recorder.task_ended(task.id, state, handoff=f"pending/{task.id}.patch")
            recorder.task_integrated(task.id)
        else:
            recorder.task_ended(task.id, state)
    recorder.record_event(JournalEventKind.END, by="engine")


def a_console() -> Tuple[TerminalConsole, io.StringIO]:
    """Build a plain console that writes to a string, whatever the real environment."""
    output = io.StringIO()
    return TerminalConsole(ModeProbe(environment={}, stdout=output, plain=True)), output


def a_meter() -> MachineMeter:
    return MachineMeter(cpu_reader=lambda: 37.0, memory_reader=lambda: (4_000_000_000, 16_000_000_000))
