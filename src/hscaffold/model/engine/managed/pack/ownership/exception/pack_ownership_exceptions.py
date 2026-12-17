from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPackOwnershipException(SEInvalidModelException):
    """Exception raised when an invalid PackOwnership is provided."""


class SEPackOwnershipInvalidFolders(SEInvalidPackOwnershipException):
    """Exception raised when an invalid ``folders`` is provided."""


class SEPackOwnershipInvalidPack(SEInvalidPackOwnershipException):
    """Exception raised when an invalid ``pack`` is provided."""
