from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPackLockException(SEInvalidModelException):
    """Exception raised when an invalid PackLock is provided."""


class SEPackLockDuplicatePin(SEInvalidPackLockException):
    """Exception raised when a duplicate pin is provided."""


class SEPackLockInvalidPacks(SEInvalidPackLockException):
    """Exception raised when an invalid ``packs`` is provided."""
