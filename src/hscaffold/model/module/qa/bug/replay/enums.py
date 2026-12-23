from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class ReplayOutcome(StrEnum):
    """What the script of a bug said when it was replayed.

    Attributes:
        NOT_REPRODUCED: The script passed on the build.
        REPRODUCED: The script failed again.
    """

    NOT_REPRODUCED = "not-reproduced"
    REPRODUCED = "reproduced"
