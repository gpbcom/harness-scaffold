from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidClarificationEditException(SEInvalidModelException):
    """Exception raised when an invalid ClarificationEdit is provided."""


class SEClarificationEditInvalidAfter(SEInvalidClarificationEditException):
    """Exception raised when an invalid ``after`` is provided."""


class SEClarificationEditInvalidBefore(SEInvalidClarificationEditException):
    """Exception raised when an invalid ``before`` is provided."""


class SEClarificationEditInvalidLine(SEInvalidClarificationEditException):
    """Exception raised when an invalid ``line`` is provided."""


class SEClarificationEditInvalidPage(SEInvalidClarificationEditException):
    """Exception raised when an invalid ``page`` is provided."""


class SEClarificationEditUnchanged(SEInvalidClarificationEditException):
    """Exception raised when an edit leaves its line as it is."""
