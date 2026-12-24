from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidGitLabLabelException(SEInvalidModelException):
    """Exception raised when an invalid GitLabLabel is provided."""


class SEGitLabLabelInvalidId(SEInvalidGitLabLabelException):
    """Exception raised when an invalid ``id`` is provided."""


class SEGitLabLabelInvalidName(SEInvalidGitLabLabelException):
    """Exception raised when an invalid ``name`` is provided."""
