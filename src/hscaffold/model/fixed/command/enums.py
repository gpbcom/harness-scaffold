from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class FixedCommandStatus(StrEnum):
    """Status of one fixed command the engine ran, decided by its exit code.

    Attributes:
        DONE: The command ended with the exit code 0.
        FAILED: The command ended with any other exit code.
    """

    DONE = "done"
    FAILED = "failed"
