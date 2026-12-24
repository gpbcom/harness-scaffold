from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidDraftEntryException(SEInvalidModelException):
    """Exception raised when an invalid DraftEntry is provided."""


class SEDraftEntryInvalidDigest(SEInvalidDraftEntryException):
    """Exception raised when an invalid ``digest`` is provided."""


class SEDraftEntryInvalidInterface(SEInvalidDraftEntryException):
    """Exception raised when an invalid ``interface`` is provided."""


class SEDraftEntryInvalidPage(SEInvalidDraftEntryException):
    """Exception raised when an invalid ``page`` is provided."""


class SEDraftEntryInvalidRoute(SEInvalidDraftEntryException):
    """Exception raised when an invalid ``route`` is provided."""


class SEDraftEntryInvalidSkeleton(SEInvalidDraftEntryException):
    """Exception raised when an invalid ``skeleton`` is provided."""
