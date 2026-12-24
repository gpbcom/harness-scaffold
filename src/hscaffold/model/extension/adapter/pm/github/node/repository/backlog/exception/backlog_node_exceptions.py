from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidBacklogNodeException(SEInvalidModelException):
    """Exception raised when an invalid BacklogNode is provided."""


class SEBacklogNodeInvalidIssues(SEInvalidBacklogNodeException):
    """Exception raised when an invalid ``issues`` is provided."""
