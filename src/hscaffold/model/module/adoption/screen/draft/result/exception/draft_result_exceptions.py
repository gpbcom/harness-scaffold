from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidDraftResultException(SEInvalidModelException):
    """Exception raised when an invalid DraftResult is provided."""


class SEDraftResultInvalidFindings(SEInvalidDraftResultException):
    """Exception raised when an invalid ``findings`` is provided."""


class SEDraftResultInvalidInterface(SEInvalidDraftResultException):
    """Exception raised when an invalid ``interface`` is provided."""


class SEDraftResultInvalidOutcome(SEInvalidDraftResultException):
    """Exception raised when an invalid ``outcome`` is provided."""


class SEDraftResultInvalidPage(SEInvalidDraftResultException):
    """Exception raised when an invalid ``page`` is provided."""


class SEDraftResultInvalidRoute(SEInvalidDraftResultException):
    """Exception raised when an invalid ``route`` is provided."""


class SEDraftResultInvalidWaitingItems(SEInvalidDraftResultException):
    """Exception raised when an invalid ``waiting_items`` is provided."""
