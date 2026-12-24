from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLinearIssueAnswerException(SEInvalidModelException):
    """Exception raised when an invalid LinearIssueAnswer is provided."""


class SELinearIssueAnswerInvalidIssue(SEInvalidLinearIssueAnswerException):
    """Exception raised when an invalid ``issue`` is provided."""
