from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class InstructionKind(StrEnum):
    """Kind of instruction an AI coding tool adapter reads.

    Attributes:
        CONTEXT: A paragraph that states no behaviour, kept out of the rules.
        RULE: An instruction that states what to do or never to do.
    """

    CONTEXT = "context"
    RULE = "rule"
