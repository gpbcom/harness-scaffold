from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class ResumeOutcome(StrEnum):
    """How a resume of an interrupted setup ended.

    Attributes:
        DECLINED: The person refused to resume, and nothing was changed.
        NO_SETUP: There was no interrupted setup to resume, and nothing was changed.
        RESUMED: The steps not done were played.
    """

    DECLINED = "declined"
    NO_SETUP = "no-setup"
    RESUMED = "resumed"
