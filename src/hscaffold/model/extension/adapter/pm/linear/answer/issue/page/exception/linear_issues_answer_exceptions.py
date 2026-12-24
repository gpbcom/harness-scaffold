from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLinearIssuesAnswerException(SEInvalidModelException):
    """Exception raised when an invalid LinearIssuesAnswer is provided."""


class SELinearIssuesAnswerInvalidIssues(SEInvalidLinearIssuesAnswerException):
    """Exception raised when an invalid ``issues`` is provided."""
