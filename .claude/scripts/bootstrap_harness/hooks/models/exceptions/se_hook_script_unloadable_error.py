from __future__ import annotations


class SEHookScriptUnloadableError(ImportError):
    """Raised when a harness script that a hook reads by its path cannot be loaded.

    Notes:
        It is an ``ImportError``, so that the hooks, which catch ``ImportError`` where a script cannot be loaded,
        treat it as they treat every other failure of an import.
    """
