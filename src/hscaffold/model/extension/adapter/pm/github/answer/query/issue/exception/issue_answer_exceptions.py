from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidIssueAnswerException(SEInvalidModelException):
    """Exception raised when an invalid IssueAnswer is provided."""


class SEIssueAnswerInvalidNode(SEInvalidIssueAnswerException):
    """Exception raised when an invalid ``node`` is provided."""
