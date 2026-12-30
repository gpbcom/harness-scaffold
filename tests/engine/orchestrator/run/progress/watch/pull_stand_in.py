from __future__ import annotations

from typing import List, Optional, Sequence

from hscaffold.engine.orchestrator.run.progress.exception import SEProgressSourceError
from hscaffold.engine.orchestrator.run.progress.pull.source.source import PullRequestSource
from hscaffold.model.engine.orchestrator.run.progress.pull.line.line import PullRequestLine


class PullRequestSourceStandIn(PullRequestSource):
    def __init__(self, lines: Optional[Sequence[PullRequestLine]] = None, fail: bool = False) -> None:
        self.lines = list(lines or [])
        self.fail = fail
        self.reads = 0

    def read(self) -> List[PullRequestLine]:
        self.reads += 1
        if self.fail:
            raise SEProgressSourceError("The Git host cannot be read.", "Check the network.")
        return self.lines
