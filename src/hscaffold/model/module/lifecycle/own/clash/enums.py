from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class ClashChoice(StrEnum):
    """What the person chooses when a file of the team takes the name of one of the harness (BR-F2-07).

    Attributes:
        OVERRIDE: The team's file is kept and hides the harness's.
        RENAME: The team's file takes another name, and the harness's file is installed.
        REPLACE: The harness's file takes the place of the team's.
    """

    OVERRIDE = "override"
    RENAME = "rename"
    REPLACE = "replace"
