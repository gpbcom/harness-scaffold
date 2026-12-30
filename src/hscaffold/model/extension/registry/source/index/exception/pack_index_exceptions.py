from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPackIndexException(SEInvalidModelException):
    """Exception raised when an invalid PackIndex is provided."""


class SEPackIndexDuplicateName(SEInvalidPackIndexException):
    """Exception raised when two entries of ``packs`` share a name."""


class SEPackIndexInvalidPacks(SEInvalidPackIndexException):
    """Exception raised when an invalid ``packs`` is provided."""
