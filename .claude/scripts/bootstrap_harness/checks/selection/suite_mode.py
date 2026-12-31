from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class SuiteMode(StrEnum):
    """Which tests a run of the done check ran: the whole suite, or only what the changes since a full run reach.

    Attributes:
        FULL (str): Every check of the change, the whole suite of each CI job it reaches (TKT-6).
        SELECTED (str): The tests the files changed since the last full run reach, with the convention tests.
    """

    FULL = "full"
    SELECTED = "selected"
