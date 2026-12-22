from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class FindingSeverity(StrEnum):
    """Weight of one finding of a review.

    Attributes:
        BLOCKING: The finding must be fixed before the ticket is approved.
        FOLLOW_UP: The finding is kept for later and never holds the merge.
    """

    BLOCKING = "blocking"
    FOLLOW_UP = "follow-up"


@unique
class ReviewDecision(StrEnum):
    """Verdict of the reviewer on a ticket.

    Attributes:
        APPROVE: The ticket is approved.
        CHANGES: The ticket needs changes.
    """

    APPROVE = "approve"
    CHANGES = "changes"


@unique
class ReviewMode(StrEnum):
    """Kind of review done.

    Attributes:
        CONFIRM: A review that only confirms the fixes of the earlier findings.
        FULL: The one full review.
    """

    CONFIRM = "confirm"
    FULL = "full"
