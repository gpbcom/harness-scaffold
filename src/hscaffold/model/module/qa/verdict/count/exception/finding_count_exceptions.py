from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidFindingCountException(SEInvalidModelException):
    """Exception raised when an invalid FindingCount is provided."""


class SEFindingCountInvalidCount(SEInvalidFindingCountException):
    """Exception raised when an invalid ``count`` is provided."""


class SEFindingCountInvalidKind(SEInvalidFindingCountException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEFindingCountInvalidRating(SEInvalidFindingCountException):
    """Exception raised when an invalid ``rating`` is provided."""
