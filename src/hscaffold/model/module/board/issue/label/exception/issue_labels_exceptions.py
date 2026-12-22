from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidIssueLabelsException(SEInvalidModelException):
    """Exception raised when an invalid IssueLabels is provided."""


class SEIssueLabelsDuplicateLabel(SEInvalidIssueLabelsException):
    """Exception raised when the approval label equals a kind label."""


class SEIssueLabelsInvalidColour(SEInvalidIssueLabelsException):
    """Exception raised when an invalid colour is provided."""


class SEIssueLabelsInvalidLabel(SEInvalidIssueLabelsException):
    """Exception raised when an invalid label is provided."""
