from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLinearProjectException(SEInvalidModelException):
    """Exception raised when an invalid LinearProject is provided."""


class SELinearProjectInvalidId(SEInvalidLinearProjectException):
    """Exception raised when an invalid ``id`` is provided."""


class SELinearProjectInvalidName(SEInvalidLinearProjectException):
    """Exception raised when an invalid ``name`` is provided."""


class SELinearProjectInvalidState(SEInvalidLinearProjectException):
    """Exception raised when an invalid ``state`` is provided."""
