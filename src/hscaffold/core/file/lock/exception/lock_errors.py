from __future__ import annotations

from hscaffold.core.exception import SEError


class SELockError(SEError):
    """Base class for every error raised while taking a lock."""


class SELockTimeoutError(SELockError):
    """Raised when a lock is still held by another holder after its timeout."""


class SELockUnavailableError(SELockError):
    """Raised when the file of a lock cannot be created or opened."""
