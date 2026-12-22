from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class GenerationPageKind(StrEnum):
    """Kind of the page an item of the record asks for.

    Attributes:
        DECISION: A decision page, made from an answer.
        QUESTION: A question page, made from a topic left open.
    """

    DECISION = "d"
    QUESTION = "q"
