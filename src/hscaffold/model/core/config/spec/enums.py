from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class SpecChangeFormat(StrEnum):
    """The way a change to a specification is proposed.

    Attributes:
        DELTA: The change is written as a delta, apart from the page.
        IN_PLACE: The page is edited in place, the default.
    """

    DELTA = "delta"
    IN_PLACE = "in-place"
