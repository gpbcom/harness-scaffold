from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLinkReadingException(SEInvalidModelException):
    """Exception raised when an invalid LinkReading is provided."""


class SELinkReadingDuplicateTicket(SEInvalidLinkReadingException):
    """Exception raised when two entries share a roadmap id."""


class SELinkReadingInvalidEntries(SEInvalidLinkReadingException):
    """Exception raised when an invalid ``entries`` is provided."""


class SELinkReadingInvalidWarnings(SEInvalidLinkReadingException):
    """Exception raised when an invalid ``warnings`` is provided."""
