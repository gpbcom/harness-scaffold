from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidGitLabBoardException(SEInvalidModelException):
    """Exception raised when an invalid GitLabBoard is provided."""


class SEGitLabBoardInvalidId(SEInvalidGitLabBoardException):
    """Exception raised when an invalid ``id`` is provided."""


class SEGitLabBoardInvalidLists(SEInvalidGitLabBoardException):
    """Exception raised when an invalid ``lists`` is provided."""


class SEGitLabBoardInvalidName(SEInvalidGitLabBoardException):
    """Exception raised when an invalid ``name`` is provided."""
