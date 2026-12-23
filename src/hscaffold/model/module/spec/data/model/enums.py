from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class EntityVerdict(StrEnum):
    """The verdict of the person on one entity of the drafted data model.

    Attributes:
        APPROVED: The person accepted the entity as drafted.
        CHANGED: The person asked for a change to the entity.
        REJECTED: The person refused the entity.
    """

    APPROVED = "approved"
    CHANGED = "changed"
    REJECTED = "rejected"


@unique
class StorageGateState(StrEnum):
    """The state of the storage gate that holds back the data model.

    Attributes:
        LIFTED: The gate is lifted.
        NOT_APPLICABLE: The project stores nothing, so there is no gate.
        OPEN: The gate is open for the person's answer.
        WAITING: The gate waits on an earlier answer.
    """

    LIFTED = "lifted"
    NOT_APPLICABLE = "not-applicable"
    OPEN = "open"
    WAITING = "waiting"
