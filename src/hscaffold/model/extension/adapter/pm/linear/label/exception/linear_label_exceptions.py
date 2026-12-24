from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLinearLabelException(SEInvalidModelException):
    """Exception raised when an invalid LinearLabel is provided."""


class SELinearLabelInvalidId(SEInvalidLinearLabelException):
    """Exception raised when an invalid ``id`` is provided."""


class SELinearLabelInvalidName(SEInvalidLinearLabelException):
    """Exception raised when an invalid ``name`` is provided."""
