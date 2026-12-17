from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidEngineRangeException(SEInvalidModelException):
    """Exception raised when an invalid EngineRange is provided."""


class SEEngineRangeInvalidText(SEInvalidEngineRangeException):
    """Exception raised when an invalid ``text`` is provided."""


class SEEngineRangeInvalidVersion(SEInvalidEngineRangeException):
    """Exception raised when an invalid engine version is provided."""
