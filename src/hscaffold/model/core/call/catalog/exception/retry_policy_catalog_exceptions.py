from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRetryPolicyCatalogException(SEInvalidModelException):
    """Base class of every exception raised while validating the retry policy catalogue."""


class SERetryPolicyCatalogInvalidEntry(SEInvalidRetryPolicyCatalogException):
    """Raised when an entry of the retry policy catalogue is invalid."""


class SERetryPolicyCatalogInvalidKey(SEInvalidRetryPolicyCatalogException):
    """Raised when a key of the retry policy catalogue is invalid."""


class SERetryPolicyCatalogInvalidPolicies(SEInvalidRetryPolicyCatalogException):
    """Raised when the ``policies`` of the retry policy catalogue are invalid."""


class SERetryPolicyCatalogMissingDefault(SEInvalidRetryPolicyCatalogException):
    """Raised when the retry policy catalogue lacks the default entry of a family."""
