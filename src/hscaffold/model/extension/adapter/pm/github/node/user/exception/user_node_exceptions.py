from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidUserNodeException(SEInvalidModelException):
    """Exception raised when an invalid UserNode is provided."""


class SEUserNodeInvalidId(SEInvalidUserNodeException):
    """Exception raised when an invalid ``id`` is provided."""


class SEUserNodeInvalidLogin(SEInvalidUserNodeException):
    """Exception raised when an invalid ``login`` is provided."""


class SEUserNodeInvalidName(SEInvalidUserNodeException):
    """Exception raised when an invalid ``name`` is provided."""
