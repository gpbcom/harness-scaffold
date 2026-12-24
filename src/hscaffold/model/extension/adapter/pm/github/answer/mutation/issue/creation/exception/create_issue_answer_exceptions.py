from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCreateIssueAnswerException(SEInvalidModelException):
    """Exception raised when an invalid CreateIssueAnswer is provided."""


class SECreateIssueAnswerInvalidCreateIssue(SEInvalidCreateIssueAnswerException):
    """Exception raised when an invalid ``create_issue`` is provided."""
