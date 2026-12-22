from __future__ import annotations


class SEConventionRulesError(FileNotFoundError):
    """Raised when a file of ``tests/convention/`` of a tree, such as ``helpers.py``, cannot be loaded.

    Notes:
        It is a ``FileNotFoundError``, as the error ``checks.py`` raised before it was converted (TKT-33).
    """
