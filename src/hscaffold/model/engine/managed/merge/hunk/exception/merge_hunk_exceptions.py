from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidMergeHunkException(SEInvalidModelException):
    """Exception raised when an invalid MergeHunk is provided."""


class SEMergeHunkInvalidBaseLines(SEInvalidMergeHunkException):
    """Exception raised when invalid ``base_lines`` are provided."""


class SEMergeHunkInvalidEngineLines(SEInvalidMergeHunkException):
    """Exception raised when invalid ``engine_lines`` are provided."""


class SEMergeHunkInvalidKind(SEInvalidMergeHunkException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEMergeHunkInvalidStartLine(SEInvalidMergeHunkException):
    """Exception raised when an invalid ``start_line`` is provided."""


class SEMergeHunkInvalidTeamLines(SEInvalidMergeHunkException):
    """Exception raised when invalid ``team_lines`` are provided."""
