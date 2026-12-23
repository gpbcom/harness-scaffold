from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class AgentEndCause(StrEnum):
    """Why an agent ended without its result.

    Attributes:
        NO_ANSWER: The agent gave no answer, or an unreadable one.
        OUT_OF_CONTEXT: The agent ran out of context.
        TURN_LIMIT: The agent reached its turn limit.
    """

    NO_ANSWER = "no-answer"
    OUT_OF_CONTEXT = "out-of-context"
    TURN_LIMIT = "turn-limit"
