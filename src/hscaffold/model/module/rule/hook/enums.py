from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class HookName(StrEnum):
    """Name of a hook of the contract.

    Attributes:
        CHECK_TOUCHED: Checks the files an agent touched, when it stops.
        FORMAT_EDITED: Formats each file an agent edited.
    """

    CHECK_TOUCHED = "check-touched"
    FORMAT_EDITED = "format-edited"


@unique
class HookVerdict(StrEnum):
    """Verdict the engine gives a hook event.

    Attributes:
        ALLOW: Nothing to say, the tool goes on.
        REFUSE: The tool is sent back with the messages.
        REPORT: The messages are shown and the tool goes on.
    """

    ALLOW = "allow"
    REFUSE = "refuse"
    REPORT = "report"
