from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class HandoffStatus(StrEnum):
    """How a worker's task ended.

    Attributes:
        BLOCKED: The task could not be done, because of a file it does not own.
        DONE: The task is done and its patch is ready to integrate.
        FAILED: The task failed.
    """

    BLOCKED = "blocked"
    DONE = "done"
    FAILED = "failed"
