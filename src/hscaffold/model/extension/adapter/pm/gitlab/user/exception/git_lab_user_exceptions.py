from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidGitLabUserException(SEInvalidModelException):
    """Exception raised when an invalid GitLabUser is provided."""


class SEGitLabUserInvalidId(SEInvalidGitLabUserException):
    """Exception raised when an invalid ``id`` is provided."""


class SEGitLabUserInvalidName(SEInvalidGitLabUserException):
    """Exception raised when an invalid ``name`` is provided."""


class SEGitLabUserInvalidState(SEInvalidGitLabUserException):
    """Exception raised when an invalid ``state`` is provided."""


class SEGitLabUserInvalidUsername(SEInvalidGitLabUserException):
    """Exception raised when an invalid ``username`` is provided."""
