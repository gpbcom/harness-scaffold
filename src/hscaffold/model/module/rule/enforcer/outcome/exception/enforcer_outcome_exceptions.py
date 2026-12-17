from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidEnforcerOutcomeException(SEInvalidModelException):
    """Exception raised when an invalid EnforcerOutcome is provided."""


class SEEnforcerOutcomeInvalidFailed(SEInvalidEnforcerOutcomeException):
    """Exception raised when an invalid ``failed`` is provided."""


class SEEnforcerOutcomeInvalidFiles(SEInvalidEnforcerOutcomeException):
    """Exception raised when an invalid ``files`` is provided."""
