from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLinearIssueReferenceException(SEInvalidModelException):
    """Exception raised when an invalid LinearIssueReference is provided."""


class SELinearIssueReferenceInvalidId(SEInvalidLinearIssueReferenceException):
    """Exception raised when an invalid ``id`` is provided."""


class SELinearIssueReferenceInvalidTitle(SEInvalidLinearIssueReferenceException):
    """Exception raised when an invalid ``title`` is provided."""
