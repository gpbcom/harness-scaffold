from __future__ import annotations


class SEPublishingError(RuntimeError):
    """Raised when a branch cannot be pushed or its pull request opened, with the reason for the person."""
