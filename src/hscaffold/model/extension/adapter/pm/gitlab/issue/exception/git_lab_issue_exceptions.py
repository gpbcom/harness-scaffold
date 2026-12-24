from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidGitLabIssueException(SEInvalidModelException):
    """Exception raised when an invalid GitLabIssue is provided."""


class SEGitLabIssueInvalidAssignees(SEInvalidGitLabIssueException):
    """Exception raised when an invalid ``assignees`` is provided."""


class SEGitLabIssueInvalidDescription(SEInvalidGitLabIssueException):
    """Exception raised when an invalid ``description`` is provided."""


class SEGitLabIssueInvalidEpic(SEInvalidGitLabIssueException):
    """Exception raised when an invalid ``epic`` is provided."""


class SEGitLabIssueInvalidId(SEInvalidGitLabIssueException):
    """Exception raised when an invalid ``id`` is provided."""


class SEGitLabIssueInvalidIid(SEInvalidGitLabIssueException):
    """Exception raised when an invalid ``iid`` is provided."""


class SEGitLabIssueInvalidLabels(SEInvalidGitLabIssueException):
    """Exception raised when an invalid ``labels`` is provided."""


class SEGitLabIssueInvalidMilestone(SEInvalidGitLabIssueException):
    """Exception raised when an invalid ``milestone`` is provided."""


class SEGitLabIssueInvalidProjectId(SEInvalidGitLabIssueException):
    """Exception raised when an invalid ``project_id`` is provided."""


class SEGitLabIssueInvalidState(SEInvalidGitLabIssueException):
    """Exception raised when an invalid ``state`` is provided."""


class SEGitLabIssueInvalidTitle(SEInvalidGitLabIssueException):
    """Exception raised when an invalid ``title`` is provided."""


class SEGitLabIssueInvalidWebUrl(SEInvalidGitLabIssueException):
    """Exception raised when an invalid ``web_url`` is provided."""
