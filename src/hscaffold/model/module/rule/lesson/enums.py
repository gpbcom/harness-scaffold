from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class LessonStatus(StrEnum):
    """Where a lesson stands.

    Attributes:
        BY_DESIGN: The gap is intended and stays.
        CLOSED: The gap is closed with its proof.
        OPEN: The gap is not closed yet.
        WORKED_AROUND: The gap is avoided without being closed.
    """

    BY_DESIGN = "by-design"
    CLOSED = "closed"
    OPEN = "open"
    WORKED_AROUND = "worked-around"
