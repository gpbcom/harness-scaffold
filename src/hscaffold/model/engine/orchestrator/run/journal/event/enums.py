from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class JournalEventKind(StrEnum):
    """What one event of the run journal records.

    Attributes:
        END (str): The run ended.
        LAUNCH (str): The run was launched.
        START (str): The run started.
        STOP (str): The run was stopped.
    """

    END = "end"
    LAUNCH = "launch"
    START = "start"
    STOP = "stop"
