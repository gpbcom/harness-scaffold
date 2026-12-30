from __future__ import annotations

# Standard library imports
from typing import List, Optional

# First-party imports
from hscaffold.engine.orchestrator.run.progress.session.session import SessionProbe


class SessionProbeStandIn(SessionProbe):
    def __init__(self, alive_pids: Optional[List[int]] = None) -> None:
        super().__init__()
        self.alive_pids: List[int] = list(alive_pids or [])

    def alive(self, pid: Optional[int]) -> bool:
        return pid in self.alive_pids
