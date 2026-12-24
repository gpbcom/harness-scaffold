from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidBoardNodeException(SEInvalidModelException):
    """Exception raised when an invalid BoardNode is provided."""


class SEBoardNodeInvalidItems(SEInvalidBoardNodeException):
    """Exception raised when an invalid ``items`` is provided."""
