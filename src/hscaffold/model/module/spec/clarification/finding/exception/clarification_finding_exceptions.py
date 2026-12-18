from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidClarificationFindingException(SEInvalidModelException):
    """Exception raised when an invalid ClarificationFinding is provided."""


class SEClarificationFindingInvalidCheck(SEInvalidClarificationFindingException):
    """Exception raised when an invalid ``check`` is provided."""


class SEClarificationFindingInvalidFinding(SEInvalidClarificationFindingException):
    """Exception raised when an invalid ``finding`` is provided."""


class SEClarificationFindingInvalidLine(SEInvalidClarificationFindingException):
    """Exception raised when an invalid ``line`` is provided."""


class SEClarificationFindingInvalidOptions(SEInvalidClarificationFindingException):
    """Exception raised when invalid ``options`` are provided."""


class SEClarificationFindingInvalidPage(SEInvalidClarificationFindingException):
    """Exception raised when an invalid ``page`` is provided."""


class SEClarificationFindingInvalidRecommended(SEInvalidClarificationFindingException):
    """Exception raised when an invalid ``recommended`` is provided."""
