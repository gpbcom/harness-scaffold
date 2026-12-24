from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidNodeConnectionException(SEInvalidModelException):
    """Exception raised when an invalid NodeConnection is provided."""


class SENodeConnectionInvalidNodes(SEInvalidNodeConnectionException):
    """Exception raised when an invalid ``nodes`` is provided."""
