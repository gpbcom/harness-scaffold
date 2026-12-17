from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidGitRefusalException(SEInvalidModelException):
    """Exception raised when an invalid GitRefusal is provided."""


class SEGitRefusalInvalidAction(SEInvalidGitRefusalException):
    """Exception raised when an invalid ``action`` is provided."""


class SEGitRefusalInvalidAt(SEInvalidGitRefusalException):
    """Exception raised when an invalid ``at`` is provided."""


class SEGitRefusalInvalidTask(SEInvalidGitRefusalException):
    """Exception raised when an invalid ``task`` is provided."""
