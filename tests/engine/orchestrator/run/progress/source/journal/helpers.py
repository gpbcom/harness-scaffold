from __future__ import annotations

import os
import subprocess
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import List, Optional

from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.engine.orchestrator.run.progress.session.session import SessionProbe
from hscaffold.engine.orchestrator.run.progress.source.journal.journal import JournalProgressSource
from hscaffold.engine.orchestrator.run.progress.timeline.timeline import RunTimeline
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.run.journal.event.enums import JournalEventKind

TICKET = "T9.99"
TITLE = "Journal progress"
SESSION_PID = 4242
START = datetime(2026, 12, 3, 9, 0, tzinfo=UTC)
NOW = START + timedelta(minutes=30)
PATCH_NAME = "pending/K01.patch"
PATCH_TEXT = (
    "diff --git a/src/a.py b/src/a.py\n"
    "+added\n"
    "+diff --git is only text here\n"
    "diff --git a/src/b.py b/src/b.py\n"
    "+added\n"
)


class SessionProbeFake(SessionProbe):
    """A probe that knows which processes live, without asking the machine."""

    def __init__(self, live: List[int]) -> None:
        super().__init__()
        self.live = live

    def alive(self, pid: Optional[int]) -> bool:
        return pid in self.live


def at(minutes: float) -> datetime:
    return START + timedelta(minutes=minutes)


def a_task(task_id: str, title: str, agent: str = "coder") -> PlanTask:
    return PlanTask.model_validate(
        {
            "id": task_id,
            "title": title,
            "agent": agent,
            "depends-on": [],
            "files": [f"src/{task_id.lower()}.py"],
            "brief": f"Build {task_id}.",
            "done-when": "It passes.",
        }
    )


def the_tasks() -> List[PlanTask]:
    return [a_task("K01", "Write one", "test-writer"), a_task("K02", "Write two"), a_task("K03", "Write three")]


def the_waves() -> List[List[PlanTask]]:
    first, second, third = the_tasks()
    return [[first, second], [third]]


def a_recorder(root: Path, clock: List[datetime]) -> JournalRecorder:
    if not (root / ".git").exists():
        subprocess.run(["git", "init", "--quiet", str(root)], check=True)
    return JournalRecorder(root / ".git", TICKET, clock=lambda: clock[0])


def a_begun_recorder(root: Path, clock: List[datetime]) -> JournalRecorder:
    recorder = a_recorder(root, clock)
    recorder.begin(["src/a.py"], [task.model_dump(mode="json", by_alias=True) for task in the_tasks()])
    return recorder


def record(
    recorder: JournalRecorder,
    clock: List[datetime],
    minutes: float,
    kind: JournalEventKind,
    pid: Optional[int] = SESSION_PID,
) -> None:
    clock[0] = at(minutes)
    recorder.record_event(kind, pid=pid)


def start(recorder: JournalRecorder, clock: List[datetime], minutes: float, task_id: str) -> None:
    clock[0] = at(minutes)
    recorder.task_started(task_id)


def end(
    recorder: JournalRecorder,
    clock: List[datetime],
    minutes: float,
    task_id: str,
    state: JournalTaskState,
    handoff: Optional[str] = None,
) -> None:
    clock[0] = at(minutes)
    recorder.task_ended(task_id, state, handoff=handoff)


def a_patch(recorder: JournalRecorder) -> Path:
    patch = recorder.location().parent / PATCH_NAME
    patch.parent.mkdir(parents=True, exist_ok=True)
    patch.write_text(PATCH_TEXT, encoding="utf-8")
    return patch


def a_healthy_run(root: Path) -> JournalRecorder:
    """K01 is handed off with a patch of two files, K02 runs and the session lives."""
    clock = [START]
    recorder = a_begun_recorder(root, clock)
    record(recorder, clock, 0, JournalEventKind.LAUNCH)
    start(recorder, clock, 1, "K01")
    start(recorder, clock, 2, "K02")
    a_patch(recorder)
    end(recorder, clock, 10, "K01", JournalTaskState.HANDED_OFF, handoff=PATCH_NAME)
    return recorder


def changed_at(recorder: JournalRecorder, moment: datetime) -> None:
    os.utime(recorder.location(), (moment.timestamp(), moment.timestamp()))


def a_source(
    recorder: JournalRecorder,
    live: Optional[List[int]] = None,
    config: Optional[OrchestratorConfig] = None,
) -> JournalProgressSource:
    probe = SessionProbeFake([SESSION_PID] if live is None else live)
    return JournalProgressSource(
        recorder,
        TITLE,
        the_tasks(),
        the_waves(),
        config=config,
        timeline=RunTimeline(probe=probe),
        now=lambda: NOW,
    )
