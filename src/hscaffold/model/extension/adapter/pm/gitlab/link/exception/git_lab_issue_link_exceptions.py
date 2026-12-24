from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidGitLabIssueLinkException(SEInvalidModelException):
    """Exception raised when an invalid GitLabIssueLink is provided."""


class SEGitLabIssueLinkInvalidIid(SEInvalidGitLabIssueLinkException):
    """Exception raised when an invalid ``iid`` is provided."""


class SEGitLabIssueLinkInvalidLinkType(SEInvalidGitLabIssueLinkException):
    """Exception raised when an invalid ``link_type`` is provided."""


class SEGitLabIssueLinkInvalidProjectId(SEInvalidGitLabIssueLinkException):
    """Exception raised when an invalid ``project_id`` is provided."""


class SEGitLabIssueLinkInvalidTitle(SEInvalidGitLabIssueLinkException):
    """Exception raised when an invalid ``title`` is provided."""
