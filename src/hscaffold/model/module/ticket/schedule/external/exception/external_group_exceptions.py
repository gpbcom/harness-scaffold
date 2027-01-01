from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidExternalGroupException(SEInvalidModelException):
    """Exception raised when an invalid ExternalGroup is provided."""


class SEExternalGroupInvalidItems(SEInvalidExternalGroupException):
    """Exception raised when an invalid ``items`` is provided."""


class SEExternalGroupInvalidKey(SEInvalidExternalGroupException):
    """Exception raised when an invalid ``key`` is provided."""
