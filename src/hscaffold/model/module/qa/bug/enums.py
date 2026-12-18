from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class BugState(StrEnum):
    """State of a bug in its life cycle.

    Attributes:
        NEW: The persona found it and nothing was reported yet.
        REPORTED: It was reported to the tracker.
        PASSING_ONCE: It passed once, and needs one more pass to be closed.
        CLOSE_PROPOSED: Its closing is proposed to the maintainer.
        CLOSED: It is closed.
        REOPENED: It came back after it was closed.
        WONT_FIX: The maintainer decided not to fix it.
        DUPLICATE: It is the duplicate of another bug.
    """

    NEW = "new"
    REPORTED = "reported"
    PASSING_ONCE = "passing-once"
    CLOSE_PROPOSED = "close-proposed"
    CLOSED = "closed"
    REOPENED = "reopened"
    WONT_FIX = "wont-fix"
    DUPLICATE = "duplicate"
