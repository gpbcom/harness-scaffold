from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidGitLabAccessTokenException(SEInvalidModelException):
    """Exception raised when an invalid GitLabAccessToken is provided."""


class SEGitLabAccessTokenInvalidScopes(SEInvalidGitLabAccessTokenException):
    """Exception raised when an invalid ``scopes`` is provided."""
