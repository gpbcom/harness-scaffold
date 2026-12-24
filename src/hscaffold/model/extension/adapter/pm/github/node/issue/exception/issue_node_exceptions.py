from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidIssueNodeException(SEInvalidModelException):
    """Exception raised when an invalid IssueNode is provided."""


class SEIssueNodeInvalidAssignees(SEInvalidIssueNodeException):
    """Exception raised when an invalid ``assignees`` is provided."""


class SEIssueNodeInvalidBody(SEInvalidIssueNodeException):
    """Exception raised when an invalid ``body`` is provided."""


class SEIssueNodeInvalidClosed(SEInvalidIssueNodeException):
    """Exception raised when an invalid ``closed`` is provided."""


class SEIssueNodeInvalidId(SEInvalidIssueNodeException):
    """Exception raised when an invalid ``id`` is provided."""


class SEIssueNodeInvalidLabels(SEInvalidIssueNodeException):
    """Exception raised when an invalid ``labels`` is provided."""


class SEIssueNodeInvalidMilestone(SEInvalidIssueNodeException):
    """Exception raised when an invalid ``milestone`` is provided."""


class SEIssueNodeInvalidNumber(SEInvalidIssueNodeException):
    """Exception raised when an invalid ``number`` is provided."""


class SEIssueNodeInvalidParent(SEInvalidIssueNodeException):
    """Exception raised when an invalid ``parent`` is provided."""


class SEIssueNodeInvalidProjectItems(SEInvalidIssueNodeException):
    """Exception raised when an invalid ``project_items`` is provided."""


class SEIssueNodeInvalidTitle(SEInvalidIssueNodeException):
    """Exception raised when an invalid ``title`` is provided."""


class SEIssueNodeInvalidUrl(SEInvalidIssueNodeException):
    """Exception raised when an invalid ``url`` is provided."""
