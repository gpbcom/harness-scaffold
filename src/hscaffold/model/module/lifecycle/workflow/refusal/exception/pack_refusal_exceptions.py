from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPackRefusalException(SEInvalidModelException):
    """Exception raised when an invalid PackRefusal is provided."""


class SEPackRefusalInvalidDetail(SEInvalidPackRefusalException):
    """Exception raised when an invalid ``detail`` is provided."""


class SEPackRefusalInvalidKind(SEInvalidPackRefusalException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEPackRefusalInvalidName(SEInvalidPackRefusalException):
    """Exception raised when an invalid ``name`` is provided."""


class SEPackRefusalInvalidReason(SEInvalidPackRefusalException):
    """Exception raised when an invalid ``reason`` is provided."""
