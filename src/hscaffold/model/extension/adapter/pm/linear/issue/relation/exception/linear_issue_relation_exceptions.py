from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLinearIssueRelationException(SEInvalidModelException):
    """Exception raised when an invalid LinearIssueRelation is provided."""


class SELinearIssueRelationInvalidId(SEInvalidLinearIssueRelationException):
    """Exception raised when an invalid ``id`` is provided."""


class SELinearIssueRelationInvalidType(SEInvalidLinearIssueRelationException):
    """Exception raised when an invalid ``type`` is provided."""
