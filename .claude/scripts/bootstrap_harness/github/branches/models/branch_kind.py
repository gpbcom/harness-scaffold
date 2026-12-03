from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class BranchKind(StrEnum):
    """What the verdict on a branch, or on a leftover ticket folder, says (TKT-25).

    Attributes:
        PROTECTED (str): ``develop``, ``master`` or ``main``: never rebased, reset or deleted.
        OPEN (str): Work in progress that is kept: an open ticket, a checked out branch, a worker that may be running.
        MERGED (str): Merged into ``develop``: delete.
        INTEGRATED (str): Its changes are in ``develop`` under other commits: delete.
        SUPERSEDED (str): Attempts of a done ticket that ``develop`` replaced, or a leftover folder: delete.
        LIVE (str): Commits of its own: the only ones to rebase onto ``develop``.
    """

    PROTECTED = "protected"
    OPEN = "open"
    MERGED = "merged"
    INTEGRATED = "integrated"
    SUPERSEDED = "superseded"
    LIVE = "live"
