from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidProjectBoardException(SEInvalidModelException):
    """Exception raised when an invalid ProjectBoard is provided."""


class SEProjectBoardInvalidName(SEInvalidProjectBoardException):
    """Exception raised when an invalid ``name`` is provided."""


class SEProjectBoardInvalidToolId(SEInvalidProjectBoardException):
    """Exception raised when an invalid ``tool_id`` is provided."""


class SEProjectBoardInvalidUrl(SEInvalidProjectBoardException):
    """Exception raised when an invalid ``url`` is provided."""
