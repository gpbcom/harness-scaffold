from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class ClaimDecision(StrEnum):
    """What the engine does with one blocker claim.

    Attributes:
        FIX (str): The file's owner fixes it.
        GIVE (str): The file is given to a task.
        NEEDLESS (str): Nothing needs to change.
        RETURN (str): The claim is returned to the worker.
        STOP_OUTSIDE (str): The run stops because no task owns the file and it lies outside the ticket's areas.
        STOP_PLAN (str): The run stops for the plan to change.
        STOP_REBUILD (str): The run stops for a rebuild.
        STOP_UNOWNED (str): The run stops because no task owns the file.
    """

    FIX = "fix"
    GIVE = "give"
    NEEDLESS = "needless"
    RETURN = "return"
    STOP_OUTSIDE = "stop-outside"
    STOP_PLAN = "stop-plan"
    STOP_REBUILD = "stop-rebuild"
    STOP_UNOWNED = "stop-unowned"
