from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class ScratchKind(StrEnum):
    """The kind of throwaway area of a read-only agent call.

    Attributes:
        EMPTY: An empty throwaway folder, for a kind with no tools.
        IN_PLACE: The project folder itself, outside Git, checked by digests.
        WORKTREE: A throwaway worktree beside the main checkout.
    """

    EMPTY = "empty"
    IN_PLACE = "in-place"
    WORKTREE = "worktree"
