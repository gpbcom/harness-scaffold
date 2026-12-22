from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class ClaimReleaseReason(StrEnum):
    """Reason a claim was released (E-F9-03).

    Attributes:
        DONE: The ticket is done.
        HANDED_OVER: The claim was handed over to another person.
        IDLE: The claim was idle for too long.
        MANUAL: The person released the claim.
    """

    DONE = "done"
    HANDED_OVER = "handed-over"
    IDLE = "idle"
    MANUAL = "manual"


@unique
class ClaimVerification(StrEnum):
    """How the person who claimed a ticket was verified (E-F9-03).

    Attributes:
        HOST_CREDENTIAL: Verified from the credential of the git host.
        STATED: Stated by the person, not verified.
    """

    HOST_CREDENTIAL = "host-credential"
    STATED = "stated"
