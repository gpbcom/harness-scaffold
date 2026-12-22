from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidSuiteResultException(SEInvalidModelException):
    """Exception raised when an invalid SuiteResult is provided."""


class SESuiteResultInvalidCount(SEInvalidSuiteResultException):
    """Exception raised when an invalid ``passed``, ``failed`` or ``skipped`` is provided."""


class SESuiteResultInvalidName(SEInvalidSuiteResultException):
    """Exception raised when an invalid ``name`` is provided."""


class SESuiteResultInvalidTime(SEInvalidSuiteResultException):
    """Exception raised when an invalid ``time_s`` is provided."""
