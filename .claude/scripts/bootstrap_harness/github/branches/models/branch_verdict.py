from __future__ import annotations

# Standard library imports
from dataclasses import dataclass
from pathlib import Path
from typing import ClassVar, Optional, Tuple

# First-party imports
from bootstrap_harness.github.branches.models.branch_kind import BranchKind
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit


@dataclass(frozen=True)
class BranchVerdict:
    """What to do with one branch, or with one leftover ticket folder.

    Attributes:
        DELETABLE (Tuple[BranchKind, ...]): The kinds of verdict that allow a deletion.
        REMOTE (str): The remote the branches on GitHub are read from.
        name (str): The branch, or the name of the folder.
        kind (BranchKind): The verdict.
        reason (str): Why, and what to do.
        remote (bool): Whether the branch is the one on GitHub.
        worktree (Optional[Path]): The worktree that has the branch checked out.
        folder (Optional[Path]): The leftover ticket folder, when the verdict is about a folder.
        own_kind (Optional[BranchKind]): The verdict its commits alone give, when being checked out made it open.

    Notes:
        - ``own_kind`` lets ``tickets.py sync`` rebase a 🌱 live branch checked out in a clean worktree, which the
          verdict keeps open so that ``prune`` never deletes it.
    """

    DELETABLE: ClassVar[Tuple[BranchKind, ...]] = (BranchKind.MERGED, BranchKind.INTEGRATED, BranchKind.SUPERSEDED)
    REMOTE: ClassVar[str] = TicketGit.REMOTE

    name: str
    kind: BranchKind
    reason: str
    remote: bool = False
    worktree: Optional[Path] = None
    folder: Optional[Path] = None
    own_kind: Optional[BranchKind] = None

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def label(self) -> str:
        """Return how the verdict names its branch: the folder, ``origin/<name>`` or the local name.

        Returns:
            str: The name printed for the branch or folder.
        """
        if self.folder is not None:
            return str(self.folder)
        return f"{self.REMOTE}/{self.name}" if self.remote else self.name

    @property
    def deletable(self) -> bool:
        """Return whether the branch or folder may be deleted: merged, integrated or superseded.

        Returns:
            bool: ``True`` for a 🧹 verdict.
        """
        return self.kind in self.DELETABLE

    @property
    def rebasable(self) -> bool:
        """Return whether the local branch has commits of its own to rebase: 🌱 live, checked out or not.

        Returns:
            bool: ``True`` for a local branch whose verdict, or the verdict of its commits alone, is live.
        """
        return not self.remote and self.folder is None and BranchKind.LIVE in (self.kind, self.own_kind)
