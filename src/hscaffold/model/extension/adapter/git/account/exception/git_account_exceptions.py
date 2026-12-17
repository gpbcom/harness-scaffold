from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidGitAccountException(SEInvalidModelException):
    """Exception raised when an invalid GitAccount is provided."""


class SEGitAccountInvalidDisplayName(SEInvalidGitAccountException):
    """Exception raised when an invalid ``display_name`` is provided."""


class SEGitAccountInvalidKind(SEInvalidGitAccountException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEGitAccountInvalidLogin(SEInvalidGitAccountException):
    """Exception raised when an invalid ``login`` is provided."""
