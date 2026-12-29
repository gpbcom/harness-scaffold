from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidMergedTicketsException(SEInvalidModelException):
    """Exception raised when an invalid MergedTickets is provided."""


class SEMergedTicketsInvalidAsOf(SEInvalidMergedTicketsException):
    """Exception raised when an invalid ``as_of`` is provided."""


class SEMergedTicketsInvalidTickets(SEInvalidMergedTicketsException):
    """Exception raised when an invalid ``tickets`` is provided."""
