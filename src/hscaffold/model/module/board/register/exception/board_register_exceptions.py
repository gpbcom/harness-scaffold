from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidBoardRegisterException(SEInvalidModelException):
    """Exception raised when an invalid BoardRegister is provided."""


class SEBoardRegisterDuplicateItem(SEInvalidBoardRegisterException):
    """Exception raised when two items share one ``roadmap_id``."""


class SEBoardRegisterInvalidItems(SEInvalidBoardRegisterException):
    """Exception raised when an invalid ``items`` is provided."""


class SEBoardRegisterInvalidUrl(SEInvalidBoardRegisterException):
    """Exception raised when an invalid ``url`` is provided."""


class SEBoardRegisterItemWithoutToolId(SEInvalidBoardRegisterException):
    """Exception raised when an item has no ``tool_id``."""
