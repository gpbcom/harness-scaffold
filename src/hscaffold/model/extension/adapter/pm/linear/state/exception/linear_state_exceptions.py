from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLinearStateException(SEInvalidModelException):
    """Exception raised when an invalid LinearState is provided."""


class SELinearStateInvalidId(SEInvalidLinearStateException):
    """Exception raised when an invalid ``id`` is provided."""


class SELinearStateInvalidName(SEInvalidLinearStateException):
    """Exception raised when an invalid ``name`` is provided."""


class SELinearStateInvalidType(SEInvalidLinearStateException):
    """Exception raised when an invalid ``type`` is provided."""
