from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidProjectNodeException(SEInvalidModelException):
    """Exception raised when an invalid ProjectNode is provided."""


class SEProjectNodeInvalidField(SEInvalidProjectNodeException):
    """Exception raised when an invalid ``field`` is provided."""


class SEProjectNodeInvalidId(SEInvalidProjectNodeException):
    """Exception raised when an invalid ``id`` is provided."""


class SEProjectNodeInvalidTitle(SEInvalidProjectNodeException):
    """Exception raised when an invalid ``title`` is provided."""


class SEProjectNodeInvalidUrl(SEInvalidProjectNodeException):
    """Exception raised when an invalid ``url`` is provided."""
