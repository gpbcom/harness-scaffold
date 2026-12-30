from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class ClaimOutcome(StrEnum):
    """What the check of one blocker claim showed.

    Attributes:
        NOT_PROVED (str): The check does not show the claimed problem.
        PROVED_ON_TREE (str): The check shows the problem on the tree as it is.
        PROVED_WITH_CHANGE (str): The check shows the problem with the claimed change.
        UNCHECKED (str): The claim could not be checked.
    """

    NOT_PROVED = "not-proved"
    PROVED_ON_TREE = "proved-on-tree"
    PROVED_WITH_CHANGE = "proved-with-change"
    UNCHECKED = "unchecked"
