from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidFailureOwnersException(SEInvalidModelException):
    """Exception raised when an invalid FailureOwners is provided."""


class SEFailureOwnersInvalidOpenTickets(SEInvalidFailureOwnersException):
    """Exception raised when an invalid ``open_tickets`` is provided."""


class SEFailureOwnersInvalidOtherFiles(SEInvalidFailureOwnersException):
    """Exception raised when an invalid ``other_files`` is provided."""


class SEFailureOwnersInvalidOwn(SEInvalidFailureOwnersException):
    """Exception raised when an invalid ``own`` is provided."""
