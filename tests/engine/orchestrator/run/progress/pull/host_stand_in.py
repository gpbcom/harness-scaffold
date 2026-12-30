from __future__ import annotations

# Standard library imports
from typing import List, Optional

# First-party imports
from hscaffold.engine.orchestrator.run.progress.exception import SEProgressSourceError
from hscaffold.engine.orchestrator.run.progress.pull.source.source import PullRequestSource
from hscaffold.model.engine.orchestrator.run.progress.pull.line.line import PullRequestLine


class PullRequestSourceStandIn(PullRequestSource):
    def __init__(self, lines: Optional[List[PullRequestLine]] = None, fail: bool = False) -> None:
        self.lines = lines if lines else []
        self.fail = fail

    def read(self) -> List[PullRequestLine]:
        if self.fail:
            raise SEProgressSourceError("The host cannot be read.", "Check the access to the host.")
        return list(self.lines)
