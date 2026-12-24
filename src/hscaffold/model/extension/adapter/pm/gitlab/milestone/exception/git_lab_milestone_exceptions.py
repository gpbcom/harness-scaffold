from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidGitLabMilestoneException(SEInvalidModelException):
    """Exception raised when an invalid GitLabMilestone is provided."""


class SEGitLabMilestoneInvalidId(SEInvalidGitLabMilestoneException):
    """Exception raised when an invalid ``id`` is provided."""


class SEGitLabMilestoneInvalidState(SEInvalidGitLabMilestoneException):
    """Exception raised when an invalid ``state`` is provided."""


class SEGitLabMilestoneInvalidTitle(SEInvalidGitLabMilestoneException):
    """Exception raised when an invalid ``title`` is provided."""
