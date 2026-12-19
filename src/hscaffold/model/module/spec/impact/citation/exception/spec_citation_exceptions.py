from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidSpecCitationException(SEInvalidModelException):
    """Exception raised when an invalid SpecCitation is provided."""


class SESpecCitationInvalidIds(SEInvalidSpecCitationException):
    """Exception raised when an invalid ``ids`` is provided."""


class SESpecCitationInvalidKind(SEInvalidSpecCitationException):
    """Exception raised when an invalid ``kind`` is provided."""


class SESpecCitationInvalidLine(SEInvalidSpecCitationException):
    """Exception raised when an invalid ``line`` is provided."""


class SESpecCitationInvalidPath(SEInvalidSpecCitationException):
    """Exception raised when an invalid ``path`` is provided."""


class SESpecCitationInvalidTask(SEInvalidSpecCitationException):
    """Exception raised when an invalid ``task`` is provided."""
