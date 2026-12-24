from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class MilestoneState(StrEnum):
    """State of a GitHub milestone.

    Attributes:
        CLOSED: The milestone is closed.
        OPEN: The milestone is open.
    """

    CLOSED = "closed"
    OPEN = "open"
