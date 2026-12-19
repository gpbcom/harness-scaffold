from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class ChangeCaller(StrEnum):
    """What calls for a change a project's requirements need.

    Attributes:
        PACK: A pack calls for the change.
        RULE: A rule calls for the change.
    """

    PACK = "pack"
    RULE = "rule"
