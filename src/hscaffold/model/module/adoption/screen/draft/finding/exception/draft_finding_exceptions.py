from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidDraftFindingException(SEInvalidModelException):
    """Exception raised when an invalid DraftFinding is provided."""


class SEDraftFindingInvalidCause(SEInvalidDraftFindingException):
    """Exception raised when an invalid ``cause`` is provided."""


class SEDraftFindingInvalidLine(SEInvalidDraftFindingException):
    """Exception raised when an invalid ``line`` is provided."""


class SEDraftFindingInvalidStatement(SEInvalidDraftFindingException):
    """Exception raised when an invalid ``statement`` is provided."""
