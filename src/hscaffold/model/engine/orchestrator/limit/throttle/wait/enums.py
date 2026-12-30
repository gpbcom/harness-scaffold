from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class ThrottleWaitReason(StrEnum):
    """Why an agent waits for the machine throttle.

    Attributes:
        RATE_LIMITED: A rate limit was met and new agents are on hold.
        RUNNING_FULL: The agents running are at their cap.
        STARTS_SPENT: The starts of the window are spent.
    """

    RATE_LIMITED = "rate-limited"
    RUNNING_FULL = "running-full"
    STARTS_SPENT = "starts-spent"
