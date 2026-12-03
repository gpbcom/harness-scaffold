from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import NamedTuple


class Worktree(NamedTuple):
    """One checkout of the repository, as ``git worktree list`` names it.

    Attributes:
        path (Path): The folder of the checkout.
        branch (str): The branch checked out there, without ``refs/heads/``, empty when none.
    """

    path: Path
    branch: str
