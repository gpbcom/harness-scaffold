from __future__ import annotations

from typing import Optional

from hscaffold.runnables.factories.runnable_factory import RunnableFactory
from tests.runnables.recording_runnable import RecordingRunnable


class RecordingRunnableFactory(RunnableFactory[RecordingRunnable]):
    """A factory that builds a recording runnable, failing at the step it was given."""

    def __init__(self, fail_at: Optional[str] = None) -> None:
        super().__init__()
        self.fail_at = fail_at

    def create(self) -> RecordingRunnable:
        return RecordingRunnable(self.fail_at)
