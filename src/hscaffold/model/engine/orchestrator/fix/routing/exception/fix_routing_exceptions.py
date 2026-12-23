from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidFixRoutingException(SEInvalidModelException):
    """Exception raised when an invalid FixRouting is provided."""


class SEFixRoutingInvalidAssumptions(SEInvalidFixRoutingException):
    """Exception raised when an invalid ``assumptions`` is provided."""


class SEFixRoutingInvalidKept(SEInvalidFixRoutingException):
    """Exception raised when an invalid ``kept`` is provided."""


class SEFixRoutingInvalidRoutes(SEInvalidFixRoutingException):
    """Exception raised when an invalid ``routes`` is provided."""
