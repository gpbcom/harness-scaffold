from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPullRequestLineException(SEInvalidModelException):
    """Exception raised when an invalid PullRequestLine is provided."""


class SEPullRequestLineInvalidBase(SEInvalidPullRequestLineException):
    """Exception raised when an invalid ``base`` is provided."""


class SEPullRequestLineInvalidConflicts(SEInvalidPullRequestLineException):
    """Exception raised when an invalid ``conflicts`` is provided."""


class SEPullRequestLineInvalidCount(SEInvalidPullRequestLineException):
    """Exception raised when an invalid count of checks is provided."""


class SEPullRequestLineInvalidNumber(SEInvalidPullRequestLineException):
    """Exception raised when an invalid ``number`` is provided."""


class SEPullRequestLineInvalidTicketId(SEInvalidPullRequestLineException):
    """Exception raised when an invalid ``ticket_id`` is provided."""
