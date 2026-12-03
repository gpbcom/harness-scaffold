from __future__ import annotations


class SECiError(Exception):
    """Base class for every error a CI script reports itself, as one line on stderr with exit code 1."""
