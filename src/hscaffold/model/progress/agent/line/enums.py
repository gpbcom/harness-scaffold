from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class AgentLineState(StrEnum):
    """State of an agent's line in the progress report.

    Attributes:
        RUNNING: The agent is working.
        WAITING: The agent is waiting for a slot.
    """

    RUNNING = "running"
    WAITING = "waiting"
