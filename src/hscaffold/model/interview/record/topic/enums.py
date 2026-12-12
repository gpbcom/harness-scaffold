from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class InterviewPart(StrEnum):
    """Part of the interview a topic belongs to.

    Attributes:
        FUNCTIONAL: A topic about what the project does.
        TECHNICAL: A topic about how the project is built.
    """

    FUNCTIONAL = "functional"
    TECHNICAL = "technical"


@unique
class TopicState(StrEnum):
    """State of one topic of the interview.

    Attributes:
        ANSWERED: Every question of the topic is answered.
        IN_PROGRESS: The topic is being answered.
        NOT_APPLICABLE: The topic does not apply, with its reason.
        OPEN: The topic is left open, with its reason.
        PENDING: The topic has not been started.
        TO_REVIEW: The topic holds proposals the person has to review.
    """

    ANSWERED = "answered"
    IN_PROGRESS = "in-progress"
    NOT_APPLICABLE = "not-applicable"
    OPEN = "open"
    PENDING = "pending"
    TO_REVIEW = "to-review"
