from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import NamedTuple


class CreatedWorktree(NamedTuple):
    """A worktree made by this run, which a failed start removes again.

    Attributes:
        path (Path): The worktree.
        branch (str): Its branch.
        made_branch (bool): Whether this run made the branch.
    """

    path: Path
    branch: str
    made_branch: bool
