from __future__ import annotations


class SEConventionRulesError(FileNotFoundError):
    """Raised when ``tests/conventions/helpers.py`` of a tree cannot be loaded.

    Notes:
        It is a ``FileNotFoundError``, as the error ``checks.py`` raised before it was converted (TKT-33).
    """
