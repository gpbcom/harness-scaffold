from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import NamedTuple


class WorkerPlace(NamedTuple):
    """Where one role of the team works.

    Attributes:
        role (str): The role.
        path (Path): Its worktree.
        branch (str): Its branch.
    """

    role: str
    path: Path
    branch: str
