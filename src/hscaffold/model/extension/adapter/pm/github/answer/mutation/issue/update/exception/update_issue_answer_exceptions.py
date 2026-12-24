from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidUpdateIssueAnswerException(SEInvalidModelException):
    """Exception raised when an invalid UpdateIssueAnswer is provided."""


class SEUpdateIssueAnswerInvalidUpdateIssue(SEInvalidUpdateIssueAnswerException):
    """Exception raised when an invalid ``update_issue`` is provided."""
