from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLinearConnectionException(SEInvalidModelException):
    """Exception raised when an invalid LinearConnection is provided."""


class SELinearConnectionInvalidNodes(SEInvalidLinearConnectionException):
    """Exception raised when an invalid ``nodes`` is provided."""
