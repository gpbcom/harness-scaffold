from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPackOverlapException(SEInvalidModelException):
    """Exception raised when an invalid PackOverlap is provided."""


class SEPackOverlapInvalidKey(SEInvalidPackOverlapException):
    """Exception raised when an invalid ``key`` is provided."""


class SEPackOverlapInvalidSetting(SEInvalidPackOverlapException):
    """Exception raised when an invalid ``setting`` is provided."""
