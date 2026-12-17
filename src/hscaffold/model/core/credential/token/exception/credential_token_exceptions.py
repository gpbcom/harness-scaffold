from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCredentialTokenException(SEInvalidModelException):
    """Base class of every exception raised while validating a credential token."""


class SECredentialTokenInvalidName(SEInvalidCredentialTokenException):
    """Exception raised when an invalid ``name`` is provided."""


class SECredentialTokenInvalidSource(SEInvalidCredentialTokenException):
    """Exception raised when an invalid ``source`` is provided."""


class SECredentialTokenInvalidValue(SEInvalidCredentialTokenException):
    """Exception raised when an invalid ``value`` is provided."""
