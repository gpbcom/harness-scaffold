from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class RunWatchState(StrEnum):
    """State the watch gives a run.

    Attributes:
        ENDED: The run reached its end.
        FAILED: The run failed.
        LIVE: The run is working.
        MERGED: The pull request of the run's ticket is merged.
        STALLED: The run has written nothing for too long.
        STOPPED: The run stopped before its end.
    """

    ENDED = "ended"
    FAILED = "failed"
    LIVE = "live"
    MERGED = "merged"
    STALLED = "stalled"
    STOPPED = "stopped"
