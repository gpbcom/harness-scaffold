from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidOverrideTargetException(SEInvalidModelException):
    """Exception raised when an invalid OverrideTarget is provided."""


class SEOverrideTargetInvalidLayers(SEInvalidOverrideTargetException):
    """Exception raised when an invalid ``layers`` is provided."""


class SEOverrideTargetInvalidPath(SEInvalidOverrideTargetException):
    """Exception raised when an invalid ``path`` is provided."""
