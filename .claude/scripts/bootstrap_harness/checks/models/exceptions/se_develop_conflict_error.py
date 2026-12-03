from __future__ import annotations

# Standard library imports
from typing import List


class SEDevelopConflictError(RuntimeError):
    """Raised when a ticket's own changes do not merge onto ``origin/develop``.

    Attributes:
        files (List[str]): The files that conflict, sorted.

    Notes:
        It is no ``SECleanTreeError``: a hook that cannot make a clean tree checks in its worktree instead, and a
        conflict with ``develop`` must never be checked on the old base in silence (TKT-6).
    """

    def __init__(self, message: str, files: List[str]) -> None:
        """Create the error.

        Args:
            message (str): What failed.
            files (List[str]): The files that conflict.
        """
        super().__init__(message)
        self.files = sorted(files)
