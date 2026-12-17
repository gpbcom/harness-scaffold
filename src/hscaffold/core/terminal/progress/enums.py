from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class StepState(StrEnum):
    """State of a long step.

    Attributes:
        DONE: The step finished.
        FAILED: The step failed.
        PENDING: The step has not begun.
        RUNNING: The step is under way.
        SKIPPED: The step was left out.
    """

    DONE = "done"
    FAILED = "failed"
    PENDING = "pending"
    RUNNING = "running"
    SKIPPED = "skipped"
