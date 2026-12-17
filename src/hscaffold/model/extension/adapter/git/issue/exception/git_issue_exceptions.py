from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidGitIssueException(SEInvalidModelException):
    """Exception raised when an invalid GitIssue is provided."""


class SEGitIssueInvalidAddress(SEInvalidGitIssueException):
    """Exception raised when an invalid ``address`` is provided."""


class SEGitIssueInvalidNumber(SEInvalidGitIssueException):
    """Exception raised when an invalid ``number`` is provided."""
