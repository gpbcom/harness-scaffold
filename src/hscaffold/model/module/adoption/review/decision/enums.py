from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class DecisionStatus(StrEnum):
    """What the person decided about a rule.

    Attributes:
        CONFIRMED: The person kept the rule as proposed.
        EDITED: The person changed the statement.
        REJECTED: The person refused the rule.
    """

    CONFIRMED = "confirmed"
    EDITED = "edited"
    REJECTED = "rejected"
