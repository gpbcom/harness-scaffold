from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidProjectOwnerNodeException(SEInvalidModelException):
    """Exception raised when an invalid ProjectOwnerNode is provided."""


class SEProjectOwnerNodeInvalidProjectsV2(SEInvalidProjectOwnerNodeException):
    """Exception raised when an invalid ``projects_v2`` is provided."""
