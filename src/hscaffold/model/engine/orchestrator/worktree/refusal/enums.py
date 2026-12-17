from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class GitAction(StrEnum):
    """A Git action reserved to a person.

    Attributes:
        COMMIT: Making a commit.
        MERGE: Merging a branch.
        PUSH: Pushing a branch.
        REBASE: Rebasing a branch.
        RESET: Resetting a branch or the working tree.
        STASH: Stashing changes.
    """

    COMMIT = "commit"
    MERGE = "merge"
    PUSH = "push"
    REBASE = "rebase"
    RESET = "reset"
    STASH = "stash"
