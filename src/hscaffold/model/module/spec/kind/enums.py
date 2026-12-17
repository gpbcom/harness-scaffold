from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class SpecOwnerKind(StrEnum):
    """Kind of owner folder a specification page sits under.

    Attributes:
        FUNCTIONAL: A capability folder of the functional specifications.
        NONE: No owner folder, the pages sit in the section folder.
        TECHNICAL: A technical capability folder.
    """

    FUNCTIONAL = "functional"
    NONE = "none"
    TECHNICAL = "technical"
