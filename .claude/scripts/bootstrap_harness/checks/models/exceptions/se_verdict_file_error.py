from __future__ import annotations


class SEVerdictFileError(Exception):
    """Raised when the verdict file of the done check cannot be read, or a page of it is out of range."""
