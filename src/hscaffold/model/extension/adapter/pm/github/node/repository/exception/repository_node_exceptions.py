from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRepositoryNodeException(SEInvalidModelException):
    """Exception raised when an invalid RepositoryNode is provided."""


class SERepositoryNodeInvalidId(SEInvalidRepositoryNodeException):
    """Exception raised when an invalid ``id`` is provided."""


class SERepositoryNodeInvalidLabels(SEInvalidRepositoryNodeException):
    """Exception raised when an invalid ``labels`` is provided."""


class SERepositoryNodeInvalidOwner(SEInvalidRepositoryNodeException):
    """Exception raised when an invalid ``owner`` is provided."""
