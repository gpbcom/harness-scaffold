from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class ApprovalKind(StrEnum):
    """What an approval of a person lets go ahead (BR-F9-02).

    Attributes:
        PLAN: The plan of a ticket is approved.
        PUSH: The code of a ticket is approved for the push.
        RELEASE: A release is approved.
    """

    PLAN = "plan"
    PUSH = "push"
    RELEASE = "release"
