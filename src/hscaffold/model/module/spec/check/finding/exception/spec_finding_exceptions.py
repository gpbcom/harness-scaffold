from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidSpecFindingException(SEInvalidModelException):
    """Exception raised when an invalid SpecFinding is provided."""


class SESpecFindingInvalidCheck(SEInvalidSpecFindingException):
    """Exception raised when an invalid ``check`` is provided."""


class SESpecFindingInvalidLine(SEInvalidSpecFindingException):
    """Exception raised when an invalid ``line`` is provided."""


class SESpecFindingInvalidMessage(SEInvalidSpecFindingException):
    """Exception raised when an invalid ``message`` is provided."""


class SESpecFindingInvalidPage(SEInvalidSpecFindingException):
    """Exception raised when an invalid ``page`` is provided."""
