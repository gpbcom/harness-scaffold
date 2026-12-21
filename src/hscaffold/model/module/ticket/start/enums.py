from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class StartPlace(StrEnum):
    """Where a ready ticket starts (D52).

    Attributes:
        CHECKOUT: The main checkout, on ``feature/tickets``.
        WORKTREE: The ticket's own worktree, as it shares only mergeable files.
    """

    CHECKOUT = "checkout"
    WORKTREE = "worktree"


@unique
class StartState(StrEnum):
    """The verdict of the start rule for one ticket (BR-F5-08).

    Attributes:
        DONE: The ticket is already done.
        HELD: The ticket waits for something, named in its reasons.
        READY: The ticket may start now.
        REVIEW: The ticket awaits the person's code review.
    """

    DONE = "done"
    HELD = "held"
    READY = "ready"
    REVIEW = "review"
