from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class JournalTaskState(StrEnum):
    """The state of one task in the run journal.

    Attributes:
        BLOCKED (str): The task ended because it needs something it cannot get.
        FAILED (str): The task ended and failed.
        HANDED_OFF (str): The task ended and its patch is waiting to be integrated.
        INTEGRATED (str): The patch of the task was integrated.
        PENDING (str): The task has not started yet.
        RUNNING (str): The task is running.
    """

    BLOCKED = "blocked"
    FAILED = "failed"
    HANDED_OFF = "handed-off"
    INTEGRATED = "integrated"
    PENDING = "pending"
    RUNNING = "running"
