from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidFixRouteException(SEInvalidModelException):
    """Exception raised when an invalid FixRoute is provided."""


class SEFixRouteInvalidBlockers(SEInvalidFixRouteException):
    """Exception raised when an invalid ``blockers`` is provided."""


class SEFixRouteInvalidTaskId(SEInvalidFixRouteException):
    """Exception raised when an invalid ``task_id`` is provided."""
