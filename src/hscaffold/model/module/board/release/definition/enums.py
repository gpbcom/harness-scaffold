from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class ReleaseDefinitionState(StrEnum):
    """Where a release of the roadmap stands.

    Attributes:
        FAILED: The last release run of the definition failed before its tag.
        PENDING: The step of the release is not reached.
        REACHED: The step of the release is reached.
        RELEASED: The release is made.
        RELEASING: A release run of the definition is going on.
    """

    FAILED = "failed"
    PENDING = "pending"
    REACHED = "reached"
    RELEASED = "released"
    RELEASING = "releasing"


@unique
class ReleaseStepKind(StrEnum):
    """The kind of the step that reaches a release.

    Attributes:
        EPIC: One epic.
        PHASE: One phase.
        TICKETS: A list of tickets.
    """

    EPIC = "epic"
    PHASE = "phase"
    TICKETS = "tickets"
