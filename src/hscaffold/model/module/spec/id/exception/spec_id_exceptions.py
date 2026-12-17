from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidSpecIdException(SEInvalidModelException):
    """Exception raised when an invalid SpecId is provided."""


class SESpecIdInvalidDigits(SEInvalidSpecIdException):
    """Exception raised when an invalid ``digits`` is provided."""


class SESpecIdInvalidNumber(SEInvalidSpecIdException):
    """Exception raised when an invalid ``number`` is provided."""


class SESpecIdInvalidOwner(SEInvalidSpecIdException):
    """Exception raised when an invalid ``owner`` is provided."""


class SESpecIdInvalidPrefix(SEInvalidSpecIdException):
    """Exception raised when an invalid ``prefix`` is provided."""
