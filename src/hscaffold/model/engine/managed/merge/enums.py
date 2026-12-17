from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class MergeHunkKind(StrEnum):
    """How one hunk of a three-way merge came out.

    Attributes:
        MERGED: One side changed the lines, or both made the same change.
        OVERLAP: Both sides changed the same lines differently.
    """

    MERGED = "merged"
    OVERLAP = "overlap"


@unique
class OverlapChoice(StrEnum):
    """Which text is kept where the two sides overlap.

    Attributes:
        ENGINE: Take the engine's text.
        TEAM: Keep the team's text, the recommended choice.
    """

    ENGINE = "engine"
    TEAM = "team"
