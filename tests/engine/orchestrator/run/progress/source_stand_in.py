from __future__ import annotations

# Standard library imports
from typing import Optional

# First-party imports
from hscaffold.engine.orchestrator.run.progress.exception import SEProgressSourceError
from hscaffold.engine.orchestrator.run.progress.source.source import ProgressSource
from hscaffold.model.engine.orchestrator.run.progress.run.snapshot.snapshot import RunSnapshot


class ProgressSourceStandIn(ProgressSource):
    def __init__(self, snapshot: Optional[RunSnapshot] = None, fail: bool = False) -> None:
        self.snapshot = snapshot
        self.fail = fail
        self.reads = 0

    def read(self) -> RunSnapshot:
        self.reads += 1
        if self.fail or self.snapshot is None:
            raise SEProgressSourceError("The journal cannot be read.", "Check the run folder.")
        return self.snapshot
