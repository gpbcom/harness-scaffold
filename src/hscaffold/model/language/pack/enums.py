from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class CodeItemKind(StrEnum):
    """Kind of item a language pack finds in the code.

    Attributes:
        CLASS: A class.
        FUNCTION: A function.
        GAP: A file the pack could not parse, reported as a gap and never raised.
        ROUTE: A route.
    """

    CLASS = "class"
    FUNCTION = "function"
    GAP = "gap"
    ROUTE = "route"


@unique
class CostClass(StrEnum):
    """Cost class of a step run by a language pack.

    Attributes:
        HEAVY: A step that takes a heavy-work slot.
        LIGHT: A step that runs at once.
    """

    HEAVY = "heavy"
    LIGHT = "light"
