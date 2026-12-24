from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLinearIssueCreateAnswerException(SEInvalidModelException):
    """Exception raised when an invalid LinearIssueCreateAnswer is provided."""


class SELinearIssueCreateAnswerInvalidIssueCreate(SEInvalidLinearIssueCreateAnswerException):
    """Exception raised when an invalid ``issue_create`` is provided."""
