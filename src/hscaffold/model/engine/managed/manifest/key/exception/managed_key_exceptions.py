from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidManagedKeyException(SEInvalidModelException):
    """Exception raised when an invalid ManagedKey is provided."""


class SEManagedKeyInvalidHash(SEInvalidManagedKeyException):
    """Exception raised when an invalid ``hash`` is provided."""


class SEManagedKeyInvalidKey(SEInvalidManagedKeyException):
    """Exception raised when an invalid ``key`` is provided."""
