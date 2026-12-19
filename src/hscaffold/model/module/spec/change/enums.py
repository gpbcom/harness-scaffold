from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class SpecChangeState(StrEnum):
    """State of one change proposal.

    Attributes:
        ARCHIVED: Kept for the record.
        MERGED: Its items are in the living pages.
        OPEN: Written and checked, not merged.
    """

    ARCHIVED = "archived"
    MERGED = "merged"
    OPEN = "open"
