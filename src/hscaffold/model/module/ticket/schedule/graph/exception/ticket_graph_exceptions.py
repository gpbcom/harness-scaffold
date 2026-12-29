from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidTicketGraphException(SEInvalidModelException):
    """Exception raised when an invalid TicketGraph is provided."""


class SETicketGraphDuplicateScenario(SEInvalidTicketGraphException):
    """Exception raised when two scenarios have one name."""


class SETicketGraphInvalidAbout(SEInvalidTicketGraphException):
    """Exception raised when an invalid ``about`` is provided."""


class SETicketGraphInvalidExternalItems(SEInvalidTicketGraphException):
    """Exception raised when an invalid ``external_items`` is provided."""


class SETicketGraphInvalidHours(SEInvalidTicketGraphException):
    """Exception raised when an invalid ``hours`` is provided."""


class SETicketGraphInvalidLanes(SEInvalidTicketGraphException):
    """Exception raised when an invalid ``lanes`` is provided."""


class SETicketGraphInvalidTickets(SEInvalidTicketGraphException):
    """Exception raised when an invalid ``tickets`` is provided."""


class SETicketGraphUnknownPrerequisite(SEInvalidTicketGraphException):
    """Exception raised when a prerequisite names no ticket of the graph."""


class SETicketGraphUnknownSize(SEInvalidTicketGraphException):
    """Exception raised when a ticket's size has no agent hours."""
