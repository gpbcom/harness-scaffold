from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class BoardMoveOutcome(StrEnum):
    """What came of moving a card (UC-F6-02).

    Attributes:
        COLUMN_MISSING: The board has no such column.
        DEGRADED: The board tool could not be reached.
        MOVED: The card was moved.
        NO_ITEM: The ticket has no item on the board.
        NO_TOOL: No board tool is configured.
        OFF: Moving cards is switched off.
        PENDING: The move is kept to be made later.
        UNCHANGED: The card was already in the column.
    """

    COLUMN_MISSING = "column-missing"
    DEGRADED = "degraded"
    MOVED = "moved"
    NO_ITEM = "no-item"
    NO_TOOL = "no-tool"
    OFF = "off"
    PENDING = "pending"
    UNCHANGED = "unchanged"


@unique
class TicketStep(StrEnum):
    """A step of a ticket that moves its card (UC-F6-02).

    Attributes:
        MERGED: The ticket was merged.
        PLAN_WRITTEN: The plan of the ticket was written.
        PULL_REQUEST_OPEN: The pull request of the ticket is open.
        RUN_STARTED: The run of the ticket started.
    """

    MERGED = "merged"
    PLAN_WRITTEN = "plan-written"
    PULL_REQUEST_OPEN = "pull-request-open"
    RUN_STARTED = "run-started"
