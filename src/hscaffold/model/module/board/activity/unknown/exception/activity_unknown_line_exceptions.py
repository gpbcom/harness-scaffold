from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidActivityUnknownLineException(SEInvalidModelException):
    """Exception raised when an invalid ActivityUnknownLine is provided."""


class SEActivityUnknownLineInvalidAccount(SEInvalidActivityUnknownLineException):
    """Exception raised when an invalid ``account`` is provided."""


class SEActivityUnknownLineInvalidTicket(SEInvalidActivityUnknownLineException):
    """Exception raised when an invalid ``ticket`` is provided."""
