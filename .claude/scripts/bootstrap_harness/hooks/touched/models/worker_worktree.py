from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import NamedTuple


class WorkerWorktree(NamedTuple):
    """A linked git worktree, where a worker agent runs (TKT-5).

    Attributes:
        top (Path): The top folder of the worktree.
        git_dir (Path): Its own git directory, resolved, where ``ticket_tree.py start`` leaves its markers.
    """

    top: Path
    git_dir: Path
