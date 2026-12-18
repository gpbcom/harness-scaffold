from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class BranchAction(StrEnum):
    """What ``prune`` does to a branch.

    Attributes:
        DELETE: The branch is deleted after the backup.
        NONE: The branch is left alone.
        REBASE: The branch is rebased onto the base branch.
    """

    DELETE = "delete"
    NONE = "none"
    REBASE = "rebase"


@unique
class BranchLocation(StrEnum):
    """Where a branch exists.

    Attributes:
        BOTH: On this machine and on the remote.
        LOCAL: On this machine only.
        REMOTE: On the remote only.
    """

    BOTH = "both"
    LOCAL = "local"
    REMOTE = "remote"


@unique
class BranchReason(StrEnum):
    """Why a branch has its verdict.

    Attributes:
        ANCESTOR: The branch is an ancestor of the base branch.
        INTEGRATED: Every change of the branch is already in the base branch under other commits.
        NOT_COMPARABLE: The branch cannot be compared with the base branch, so it is live.
        OPEN: The branch belongs to an open ticket or to another person's claim, or is checked out.
        OWN_COMMITS: The branch holds commits of its own.
        PROTECTED: The branch is the main or the development branch.
        SUPERSEDED: Every own commit of the branch belongs to done tickets.
    """

    ANCESTOR = "ancestor"
    INTEGRATED = "integrated"
    NOT_COMPARABLE = "not-comparable"
    OPEN = "open"
    OWN_COMMITS = "own-commits"
    PROTECTED = "protected"
    SUPERSEDED = "superseded"


@unique
class BranchVerdictKind(StrEnum):
    """The verdict given to a branch.

    Attributes:
        ABANDONED: The branch's own commits all belong to done tickets, so it is deleted.
        KEEP: The branch is left alone, never rebased, reset, force-pushed or deleted.
        LIVE: The branch has commits of its own, and is the only one rebased.
        MERGED: The branch is in the base branch, so it is deleted.
    """

    ABANDONED = "abandoned"
    KEEP = "keep"
    LIVE = "live"
    MERGED = "merged"
