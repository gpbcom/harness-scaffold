from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class ClassifierReason(StrEnum):
    """Why the classifier gives its verdict on a comment (UC-F6-08, step 6).

    Attributes:
        CHOICE: It leaves a choice to make.
        DISAGREEMENT: It disagrees with the change.
        NO_CHANGE: It asks for no change.
        ONE_CHANGE: It asks for one change.
        QUESTION: It asks a question.
        SEVERAL_CHANGES: It asks for several changes.
    """

    CHOICE = "choice"
    DISAGREEMENT = "disagreement"
    NO_CHANGE = "no-change"
    ONE_CHANGE = "one-change"
    QUESTION = "question"
    SEVERAL_CHANGES = "several-changes"


@unique
class ClassifierVerdict(StrEnum):
    """Whether the classifier finds that a comment asks for a simple change.

    Attributes:
        NOT_SIMPLE: It asks for more than a simple change, or for none.
        SIMPLE: It asks for a simple change.
    """

    NOT_SIMPLE = "not-simple"
    SIMPLE = "simple"
