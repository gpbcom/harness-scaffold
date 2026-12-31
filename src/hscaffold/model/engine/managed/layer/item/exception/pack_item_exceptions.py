from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPackItemException(SEInvalidModelException):
    """Exception raised when an invalid PackItem is provided."""


class SEPackItemInvalidFields(SEInvalidPackItemException):
    """Exception raised when an invalid ``fields`` is provided."""


class SEPackItemInvalidKey(SEInvalidPackItemException):
    """Exception raised when an invalid ``key`` is provided."""


class SEPackItemInvalidOrigin(SEInvalidPackItemException):
    """Exception raised when an invalid ``origin`` is provided."""
