from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidGitLabBoardListException(SEInvalidModelException):
    """Exception raised when an invalid GitLabBoardList is provided."""


class SEGitLabBoardListInvalidId(SEInvalidGitLabBoardListException):
    """Exception raised when an invalid ``id`` is provided."""


class SEGitLabBoardListInvalidLabel(SEInvalidGitLabBoardListException):
    """Exception raised when an invalid ``label`` is provided."""


class SEGitLabBoardListInvalidPosition(SEInvalidGitLabBoardListException):
    """Exception raised when an invalid ``position`` is provided."""
