from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLineCitationException(SEInvalidModelException):
    """Exception raised when an invalid LineCitation is provided."""


class SELineCitationInvalidLine(SEInvalidLineCitationException):
    """Exception raised when an invalid ``line`` is provided."""


class SELineCitationInvalidSpecIds(SEInvalidLineCitationException):
    """Exception raised when an invalid ``spec_ids`` is provided."""
