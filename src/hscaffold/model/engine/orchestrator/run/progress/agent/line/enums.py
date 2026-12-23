from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class AgentLineState(StrEnum):
    """State of an agent's line in the progress report.

    Attributes:
        RUNNING: The agent is working.
        WAITING: The agent is waiting for a slot.
        CAPPED: The agent reached its turn limit.
        DEADLOCKED: The agent is blocked by agents that wait on each other.
        FAILED: The agent failed.
        SILENT: The agent has written nothing for too long.
        STOPPED: The agent's run is not live.
    """

    RUNNING = "running"
    WAITING = "waiting"
    CAPPED = "capped"
    DEADLOCKED = "deadlocked"
    FAILED = "failed"
    SILENT = "silent"
    STOPPED = "stopped"
