from __future__ import annotations

# Standard library imports
import re
from dataclasses import dataclass
from pathlib import Path
from typing import ClassVar, FrozenSet, Optional


@dataclass(frozen=True)
class WorkerUse:
    """What still uses the workers' worktrees, read once per classification of the branches (TKT-25).

    Attributes:
        RUN_IN_BRANCH (re.Pattern[str]): A worker's branch, ``worktree-<run>-<agent>``, with the ID of its workflow run.
        locked (FrozenSet[Path]): The worktrees ``git worktree lock`` holds, resolved: Claude Code locks one while
            its agent runs.
        runs (FrozenSet[str]): The workflow runs that still run.
        handed_off_trees (FrozenSet[Path]): The worktrees a pending hand-off of an open ticket names, resolved.
        handed_off_branches (FrozenSet[str]): The branches a pending hand-off of an open ticket names.
        tickets_open (bool): Whether a ticket is open.

    Notes:
        - A worker's branch whose name carries no run ID, as before the runs named their worktrees, keeps the rule of
          before: it is in use while a ticket is open.
    """

    RUN_IN_BRANCH: ClassVar[re.Pattern[str]] = re.compile(r"^worktree-(wf_[0-9a-f]+-[0-9a-f]+)-\d+$")

    locked: FrozenSet[Path]
    runs: FrozenSet[str]
    handed_off_trees: FrozenSet[Path]
    handed_off_branches: FrozenSet[str]
    tickets_open: bool

    ############################
    # Publicly Exposed Methods #
    ############################

    def reason(self, branch: str, worktree: Optional[Path]) -> Optional[str]:
        """Return why a worker's branch is still in use, or None when nothing uses it any more.

        Args:
            branch (str): The worker's branch, ``worktree-...``.
            worktree (Optional[Path]): The worktree that has it checked out, if any.

        Returns:
            Optional[str]: Why it is kept, or None when it is judged like any branch.
        """
        tree = worktree.resolve() if worktree is not None else None
        if tree is not None and tree in self.locked:
            return "its worktree is locked: its agent runs"
        if branch in self.handed_off_branches or (tree is not None and tree in self.handed_off_trees):
            return "its hand-off waits to be integrated"
        found = self.RUN_IN_BRANCH.match(branch)
        if found is None:
            return "a ticket is open: its workers may be running" if self.tickets_open else None
        if found.group(1) in self.runs:
            return f"its workflow run {found.group(1)} still runs"
        return None
