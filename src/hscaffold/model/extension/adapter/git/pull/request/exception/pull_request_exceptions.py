from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPullRequestException(SEInvalidModelException):
    """Exception raised when an invalid PullRequest is provided."""


class SEPullRequestInvalidAddress(SEInvalidPullRequestException):
    """Exception raised when an invalid ``address`` is provided."""


class SEPullRequestInvalidApprovals(SEInvalidPullRequestException):
    """Exception raised when an invalid ``approvals`` is provided."""


class SEPullRequestInvalidBase(SEInvalidPullRequestException):
    """Exception raised when an invalid ``base`` is provided."""


class SEPullRequestInvalidChecks(SEInvalidPullRequestException):
    """Exception raised when an invalid ``checks`` is provided."""


class SEPullRequestInvalidDraft(SEInvalidPullRequestException):
    """Exception raised when an invalid ``draft`` is provided."""


class SEPullRequestInvalidHead(SEInvalidPullRequestException):
    """Exception raised when an invalid ``head`` is provided."""


class SEPullRequestInvalidHeadCommit(SEInvalidPullRequestException):
    """Exception raised when an invalid ``head_commit`` is provided."""


class SEPullRequestInvalidLabels(SEInvalidPullRequestException):
    """Exception raised when an invalid ``labels`` is provided."""


class SEPullRequestInvalidMergeable(SEInvalidPullRequestException):
    """Exception raised when an invalid ``mergeable`` is provided."""


class SEPullRequestInvalidNumber(SEInvalidPullRequestException):
    """Exception raised when an invalid ``number`` is provided."""


class SEPullRequestInvalidReviewState(SEInvalidPullRequestException):
    """Exception raised when an invalid ``review_state`` is provided."""


class SEPullRequestInvalidState(SEInvalidPullRequestException):
    """Exception raised when an invalid ``state`` is provided."""
