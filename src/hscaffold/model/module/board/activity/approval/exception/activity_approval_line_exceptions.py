from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidActivityApprovalLineException(SEInvalidModelException):
    """Exception raised when an invalid ActivityApprovalLine is provided."""


class SEActivityApprovalLineInvalidAuthor(SEInvalidActivityApprovalLineException):
    """Exception raised when an invalid ``author`` is provided."""


class SEActivityApprovalLineInvalidKind(SEInvalidActivityApprovalLineException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEActivityApprovalLineInvalidPeople(SEInvalidActivityApprovalLineException):
    """Exception raised when an invalid ``people`` is provided."""


class SEActivityApprovalLineInvalidRoles(SEInvalidActivityApprovalLineException):
    """Exception raised when an invalid ``roles`` is provided."""


class SEActivityApprovalLineInvalidTicket(SEInvalidActivityApprovalLineException):
    """Exception raised when an invalid ``ticket`` is provided."""
