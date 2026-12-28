from __future__ import annotations

# Standard library imports
import json
import time
from pathlib import Path
from typing import ClassVar, List

# First-party imports
from bootstrap_harness.reports.progress.commands.progress_command import ProgressCommand
from bootstrap_harness.reports.progress.progress_paths import ProgressPaths


class WatchProbe(ProgressCommand):
    """A ``progress.py`` with a stall limit of five minutes, whose clock only its own sleeps move.

    Notes:
        - Each sleep moves the clock forward by the seconds asked, without waiting.
        - The sleep number ``end_after`` appends an end event to the run's journal, so the next report ends the watch.
    """

    STALL_S: ClassVar[int] = 5 * 60

    def __init__(self, main: Path, journal: Path, end_after: int) -> None:
        self.journal = journal
        self.end_after = end_after
        self.now = time.time()
        self.sleeps: List[float] = []
        super().__init__(paths=ProgressPaths(repository=main), clock=self._clock, sleep=self._sleep)

    def _clock(self) -> float:
        return self.now

    def _sleep(self, seconds: float) -> None:
        self.sleeps.append(seconds)
        self.now += seconds
        if len(self.sleeps) == self.end_after:
            with self.journal.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps({"type": "completed"}) + "\n")
