from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPackIndexMatchException(SEInvalidModelException):
    """Exception raised when an invalid PackIndexMatch is provided."""


class SEPackIndexMatchInvalidEntry(SEInvalidPackIndexMatchException):
    """Exception raised when an invalid ``entry`` is provided."""


class SEPackIndexMatchInvalidIndex(SEInvalidPackIndexMatchException):
    """Exception raised when an invalid ``index`` is provided."""
