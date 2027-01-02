from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class JournalEventKind(StrEnum):
    """What one event of the run journal records.

    Attributes:
        END (str): The run ended.
        LAUNCH (str): The run was launched.
        SLOT_GIVE_UP (str): A task gave up waiting for a slot.
        START (str): The run started.
        STOP (str): The run was stopped.
        THROTTLE_WAIT (str): A task waited for the throttle.
    """

    END = "end"
    LAUNCH = "launch"
    SLOT_GIVE_UP = "slot-give-up"
    START = "start"
    STOP = "stop"
    THROTTLE_WAIT = "throttle-wait"
