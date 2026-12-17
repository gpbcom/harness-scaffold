from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class ReasoningKind(StrEnum):
    """Kind of setting a provider uses to control how much a model reasons.

    Attributes:
        EFFORT: A named effort level.
        REASONING_EFFORT: A named reasoning effort level.
        THINKING_BUDGET: A budget of thinking tokens.
    """

    EFFORT = "effort"
    REASONING_EFFORT = "reasoning-effort"
    THINKING_BUDGET = "thinking-budget"


@unique
class ReasoningLevel(StrEnum):
    """Provider-neutral level of reasoning an agent run is asked for.

    Attributes:
        HIGH: The deepest reasoning.
        LOW: The lightest reasoning.
        MEDIUM: The middle reasoning.
    """

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
