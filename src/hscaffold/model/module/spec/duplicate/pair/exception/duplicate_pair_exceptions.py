from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidDuplicatePairException(SEInvalidModelException):
    """Exception raised when an invalid DuplicatePair is provided."""


class SEDuplicatePairInvalidFirst(SEInvalidDuplicatePairException):
    """Exception raised when an invalid ``first`` is provided."""


class SEDuplicatePairInvalidFirstId(SEInvalidDuplicatePairException):
    """Exception raised when an invalid ``first_id`` is provided."""


class SEDuplicatePairInvalidKind(SEInvalidDuplicatePairException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEDuplicatePairInvalidReasons(SEInvalidDuplicatePairException):
    """Exception raised when invalid ``reasons`` are provided."""


class SEDuplicatePairInvalidSecond(SEInvalidDuplicatePairException):
    """Exception raised when an invalid ``second`` is provided."""


class SEDuplicatePairInvalidSecondId(SEInvalidDuplicatePairException):
    """Exception raised when an invalid ``second_id`` is provided."""


class SEDuplicatePairInvalidShared(SEInvalidDuplicatePairException):
    """Exception raised when invalid ``shared`` names are provided."""


class SEDuplicatePairInvalidStatus(SEInvalidDuplicatePairException):
    """Exception raised when an invalid ``status`` is provided."""


class SEDuplicatePairSamePage(SEInvalidDuplicatePairException):
    """Exception raised when both sides of a pair are the same page or the same id."""
