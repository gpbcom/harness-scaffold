from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class FindingStatus(StrEnum):
    """The status of a finding in a repair cycle.

    Attributes:
        OPEN (str): Some role still has to repair it.
        REPAIRED (str): Every role it is assigned to repaired it.
        ESCALATED (str): It went to the maintainer.
    """

    OPEN = "open"
    REPAIRED = "repaired"
    ESCALATED = "escalated"
