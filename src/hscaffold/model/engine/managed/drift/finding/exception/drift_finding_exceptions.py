from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidDriftFindingException(SEInvalidModelException):
    """Exception raised when an invalid DriftFinding is provided."""


class SEDriftFindingInvalidDetail(SEInvalidDriftFindingException):
    """Exception raised when an invalid ``detail`` is provided."""


class SEDriftFindingInvalidPath(SEInvalidDriftFindingException):
    """Exception raised when an invalid ``path`` is provided."""


class SEDriftFindingInvalidState(SEInvalidDriftFindingException):
    """Exception raised when an invalid ``state`` is provided."""
