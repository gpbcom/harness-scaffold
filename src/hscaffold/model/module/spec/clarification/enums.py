from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class ClarificationAnswer(StrEnum):
    """What the person answers to a clarification question.

    Attributes:
        KEEP: Keep the text as it is.
        SKIP: Leave the question for later.
    """

    KEEP = "keep"
    SKIP = "skip"


@unique
class ClarificationCheck(StrEnum):
    """The semantic check a clarification question comes from.

    Attributes:
        CONTRADICTION: Two statements contradict each other.
        DATA_MODEL: The text does not match the data model.
        DRIFT: The text drifted from the one it follows.
        GLOSSARY: A term differs from the glossary.
        MEASURE: A measure is missing or unclear.
        WORDING: The wording is ambiguous.
    """

    CONTRADICTION = "contradiction"
    DATA_MODEL = "data-model"
    DRIFT = "drift"
    GLOSSARY = "glossary"
    MEASURE = "measure"
    WORDING = "wording"


@unique
class ClarificationMode(StrEnum):
    """How a clarification finding is shown.

    Attributes:
        ASKED: Asked to the person.
        WARNING: Reported as a warning.
    """

    ASKED = "asked"
    WARNING = "warning"
