from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class AnswerState(StrEnum):
    """State of one answer of the interview.

    Attributes:
        ANSWERED: The person gave the answer.
        NOT_APPLICABLE: The question does not apply, with its reason.
        OPEN: The question is left open, with its reason.
        PROPOSED: The agent, the scan or a pack proposed the answer and the person has not chosen it yet.
    """

    ANSWERED = "answered"
    NOT_APPLICABLE = "not-applicable"
    OPEN = "open"
    PROPOSED = "proposed"
