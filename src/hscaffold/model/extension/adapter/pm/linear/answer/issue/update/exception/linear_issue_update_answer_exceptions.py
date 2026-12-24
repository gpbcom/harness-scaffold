from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLinearIssueUpdateAnswerException(SEInvalidModelException):
    """Exception raised when an invalid LinearIssueUpdateAnswer is provided."""


class SELinearIssueUpdateAnswerInvalidIssueUpdate(SEInvalidLinearIssueUpdateAnswerException):
    """Exception raised when an invalid ``issue_update`` is provided."""
