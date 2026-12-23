from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class ApplicationShotOutcome(StrEnum):
    """What a run did with one shot of a running application.

    Attributes:
        FAILED: The capture of the shot failed.
        NOT_CAPTURED: The shot was not captured.
        NOT_REACHED: The screen or the state could not be reached.
        REFUSED: The shot was refused.
        TAKEN: The PNG was taken.
        UNCHANGED: The PNG already matched its sources.
    """

    FAILED = "failed"
    NOT_CAPTURED = "not-captured"
    NOT_REACHED = "not-reached"
    REFUSED = "refused"
    TAKEN = "taken"
    UNCHANGED = "unchanged"
