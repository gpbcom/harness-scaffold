from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidReviewPlaceholdersException(SEInvalidModelException):
    """Exception raised when an invalid ReviewPlaceholders is provided."""


class SEReviewPlaceholdersInvalidAssumptions(SEInvalidReviewPlaceholdersException):
    """Exception raised when an invalid ``assumptions`` is provided."""


class SEReviewPlaceholdersInvalidDiff(SEInvalidReviewPlaceholdersException):
    """Exception raised when an invalid ``diff`` is provided."""


class SEReviewPlaceholdersInvalidFindings(SEInvalidReviewPlaceholdersException):
    """Exception raised when an invalid ``findings`` is provided."""


class SEReviewPlaceholdersInvalidTicket(SEInvalidReviewPlaceholdersException):
    """Exception raised when an invalid ``ticket`` is provided."""


class SEReviewPlaceholdersInvalidTicketFile(SEInvalidReviewPlaceholdersException):
    """Exception raised when an invalid ``ticket_file`` is provided."""
