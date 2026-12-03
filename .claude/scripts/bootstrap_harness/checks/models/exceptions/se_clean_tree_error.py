from __future__ import annotations


class SECleanTreeError(RuntimeError):
    """Raised when the clean worktree of the checks cannot be made.

    Notes:
        It is a ``RuntimeError``, as the error ``checks.py`` raised before it was converted (TKT-33): the hooks that
        make a clean tree catch ``RuntimeError`` and run their checks in the worktree instead.
    """
