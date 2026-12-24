from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLinearIssueRelationCreateAnswerException(SEInvalidModelException):
    """Exception raised when an invalid LinearIssueRelationCreateAnswer is provided."""


class SELinearIssueRelationCreateAnswerInvalidIssueRelationCreate(SEInvalidLinearIssueRelationCreateAnswerException):
    """Exception raised when an invalid ``issue_relation_create`` is provided."""
