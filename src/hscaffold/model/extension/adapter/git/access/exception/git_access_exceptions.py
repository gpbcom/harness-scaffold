from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidGitAccessException(SEInvalidModelException):
    """Exception raised when an invalid GitAccess is provided."""


class SEGitAccessInvalidAccount(SEInvalidGitAccessException):
    """Exception raised when an invalid ``account`` is provided."""


class SEGitAccessInvalidNeededScopes(SEInvalidGitAccessException):
    """Exception raised when an invalid ``needed_scopes`` is provided."""


class SEGitAccessInvalidScopes(SEInvalidGitAccessException):
    """Exception raised when an invalid ``scopes`` is provided."""
