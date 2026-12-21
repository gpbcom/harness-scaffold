from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLinterOutcomeException(SEInvalidModelException):
    """Exception raised when an invalid LinterOutcome is provided."""


class SELinterOutcomeInvalidRules(SEInvalidLinterOutcomeException):
    """Exception raised when an invalid ``rules`` is provided."""


class SELinterOutcomeInvalidUnread(SEInvalidLinterOutcomeException):
    """Exception raised when an invalid ``unread`` is provided."""
