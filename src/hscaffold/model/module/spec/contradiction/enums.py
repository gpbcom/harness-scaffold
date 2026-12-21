from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class ContradictionStatus(StrEnum):
    """The state of a contradiction candidate.

    Attributes:
        CLEARED: The two statements do not contradict each other.
        CONFIRMED: The two statements contradict each other.
        POSSIBLE: The two statements may contradict each other, not judged yet.
    """

    CLEARED = "cleared"
    CONFIRMED = "confirmed"
    POSSIBLE = "possible"


@unique
class ContradictionValueKind(StrEnum):
    """The kind of a value found in a statement.

    Attributes:
        ENUM: A member of a closed list.
        LIMIT: A bound such as ``at most``.
        MODAL: An obligation such as ``must not``.
        NUMBER: A number, with its unit if any.
    """

    ENUM = "enum"
    LIMIT = "limit"
    MODAL = "modal"
    NUMBER = "number"
