from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class CallStatus(StrEnum):
    """How one one-off call ended.

    Attributes:
        DONE: The call ran and gave its answer.
        FAILED: The call ran and failed.
        REFUSED: The call was refused before it ran.
    """

    DONE = "done"
    FAILED = "failed"
    REFUSED = "refused"
