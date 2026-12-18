from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class SpecCoverageState(StrEnum):
    """State of one row of the coverage of the code by the specifications.

    Attributes:
        COVERED: A page covers the item.
        EMPTY: The row names no page.
        INVALID: The row names a page that does not exist or does not cover the item.
        MISSING: The item has no row.
        STALE: The row points at a line that moved.
    """

    COVERED = "covered"
    EMPTY = "empty"
    INVALID = "invalid"
    MISSING = "missing"
    STALE = "stale"
