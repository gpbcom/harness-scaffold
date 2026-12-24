from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidAddSubIssueAnswerException(SEInvalidModelException):
    """Exception raised when an invalid AddSubIssueAnswer is provided."""


class SEAddSubIssueAnswerInvalidAddSubIssue(SEInvalidAddSubIssueAnswerException):
    """Exception raised when an invalid ``add_sub_issue`` is provided."""
