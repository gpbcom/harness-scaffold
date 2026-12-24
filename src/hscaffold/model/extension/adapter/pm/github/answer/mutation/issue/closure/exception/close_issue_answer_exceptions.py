from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCloseIssueAnswerException(SEInvalidModelException):
    """Exception raised when an invalid CloseIssueAnswer is provided."""


class SECloseIssueAnswerInvalidCloseIssue(SEInvalidCloseIssueAnswerException):
    """Exception raised when an invalid ``close_issue`` is provided."""
