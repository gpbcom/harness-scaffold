from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidGitLabEpicException(SEInvalidModelException):
    """Exception raised when an invalid GitLabEpic is provided."""


class SEGitLabEpicInvalidDescription(SEInvalidGitLabEpicException):
    """Exception raised when an invalid ``description`` is provided."""


class SEGitLabEpicInvalidId(SEInvalidGitLabEpicException):
    """Exception raised when an invalid ``id`` is provided."""


class SEGitLabEpicInvalidIid(SEInvalidGitLabEpicException):
    """Exception raised when an invalid ``iid`` is provided."""


class SEGitLabEpicInvalidTitle(SEInvalidGitLabEpicException):
    """Exception raised when an invalid ``title`` is provided."""
