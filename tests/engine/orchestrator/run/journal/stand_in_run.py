from __future__ import annotations

# Standard library imports
import os
from datetime import UTC, datetime
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState


class JournalStandInRun:
    OWN_FILES = ["src/stand-in.py"]

    def __init__(
        self,
        git_dir: Path,
        ticket: str,
        tasks: Sequence[Dict[str, JsonValue]],
        waves: Sequence[Sequence[str]],
        log_path: Path,
        clock: Optional[Callable[[], datetime]] = None,
        stop_before: Optional[str] = None,
    ) -> None:
        self.git_dir = git_dir
        self.ticket = ticket
        self.tasks = tasks
        self.waves = waves
        self.log_path = log_path
        self.clock = clock if clock else self._fixed_clock
        self.stop_before = stop_before
        self.recorder = JournalRecorder(git_dir, ticket, clock=self.clock)

    def _fixed_clock(self) -> datetime:
        return datetime(2026, 12, 3, 9, 12, 0, tzinfo=UTC)

    def _work(self, task_id: str) -> None:
        with self.log_path.open("a", encoding="utf-8", newline="\n") as log:
            log.write(task_id + "\n")

    def run(self) -> List[str]:
        started: List[str] = []
        journal = self.recorder.begin(self.OWN_FILES, self.tasks)
        for wave in self.recorder.planner.remaining_waves(journal, self.waves):
            for task_id in wave:
                if task_id == self.stop_before:
                    os._exit(1)
                self.recorder.task_started(task_id)
                started.append(task_id)
                self._work(task_id)
                self.recorder.task_ended(task_id, JournalTaskState.HANDED_OFF, handoff=f"pending/{task_id}.patch")
            for task_id in wave:
                self.recorder.task_integrated(task_id)
        return started
