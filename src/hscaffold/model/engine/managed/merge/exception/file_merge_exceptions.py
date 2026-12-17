from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidFileMergeException(SEInvalidModelException):
    """Exception raised when an invalid FileMerge is provided."""


class SEFileMergeInvalidBaseText(SEInvalidFileMergeException):
    """Exception raised when an invalid ``base_text`` is provided."""


class SEFileMergeInvalidEngineText(SEInvalidFileMergeException):
    """Exception raised when an invalid ``engine_text`` is provided."""


class SEFileMergeInvalidHunks(SEInvalidFileMergeException):
    """Exception raised when invalid ``hunks`` are provided."""


class SEFileMergeInvalidPath(SEInvalidFileMergeException):
    """Exception raised when an invalid ``path`` is provided."""


class SEFileMergeInvalidTeamText(SEInvalidFileMergeException):
    """Exception raised when an invalid ``team_text`` is provided."""
