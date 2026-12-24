from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRoleHoldersException(SEInvalidModelException):
    """Exception raised when an invalid RoleHolders is provided."""


class SERoleHoldersInvalidPeople(SEInvalidRoleHoldersException):
    """Exception raised when an invalid ``people`` is provided."""


class SERoleHoldersInvalidRole(SEInvalidRoleHoldersException):
    """Exception raised when an invalid ``role`` is provided."""
