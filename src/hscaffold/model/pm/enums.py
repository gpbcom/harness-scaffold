from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class BoardItemKind(StrEnum):
    """Kind of item a project-management board holds.

    Attributes:
        EPIC: An epic.
        PHASE: A phase.
        TICKET: A ticket.
    """

    EPIC = "epic"
    PHASE = "phase"
    TICKET = "ticket"


@unique
class FiledIssueKind(StrEnum):
    """Kind of issue the engine files in a project-management tool.

    Attributes:
        AMBIGUITY: An ambiguity found in the specifications.
        BUG: A bug.
        CUSTOMER: A customer request.
        USABILITY: A usability finding.
    """

    AMBIGUITY = "ambiguity"
    BUG = "bug"
    CUSTOMER = "customer"
    USABILITY = "usability"


@unique
class LinkKind(StrEnum):
    """Kind of link between two board items.

    Attributes:
        BLOCKED_BY: The item is blocked by another.
        PARENT: The item has a parent.
    """

    BLOCKED_BY = "blocked-by"
    PARENT = "parent"


@unique
class PmCapability(StrEnum):
    """What a project-management tool may offer, and what a lack of it is reported against.

    Attributes:
        ASSIGNEES: The assignees of an item.
        BLOCKED_BY_LINKS: The blocked-by links.
        LABELS: The labels.
        MILESTONES: The milestones.
        PARENT_LINKS: The parent links.
        TRANSITIONS: The moves of an item between columns.
    """

    ASSIGNEES = "assignees"
    BLOCKED_BY_LINKS = "blocked-by-links"
    LABELS = "labels"
    MILESTONES = "milestones"
    PARENT_LINKS = "parent-links"
    TRANSITIONS = "transitions"


@unique
class TicketState(StrEnum):
    """State of a ticket on the board.

    Attributes:
        BACKLOG: Not planned yet.
        DONE: Merged.
        IN_REVIEW: Waiting for review.
        PLANNED: Planned and approved.
        READY: Ready to run.
        RUNNING: Being run.
    """

    BACKLOG = "backlog"
    DONE = "done"
    IN_REVIEW = "in-review"
    PLANNED = "planned"
    READY = "ready"
    RUNNING = "running"
