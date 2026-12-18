from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class RetroRole(StrEnum):
    """Role of the agent that wrote a retro-spec report.

    Attributes:
        REVIEWER: The agent that reviews a page against the code.
        WRITER: The agent that writes a page from the code.
    """

    REVIEWER = "reviewer"
    WRITER = "writer"
