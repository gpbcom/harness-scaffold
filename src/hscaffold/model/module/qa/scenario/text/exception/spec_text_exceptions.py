from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidSpecTextException(SEInvalidModelException):
    """Exception raised when an invalid SpecText is provided."""


class SESpecTextInvalidSpecId(SEInvalidSpecTextException):
    """Exception raised when an invalid ``spec_id`` is provided."""


class SESpecTextInvalidText(SEInvalidSpecTextException):
    """Exception raised when an invalid ``text`` is provided."""
