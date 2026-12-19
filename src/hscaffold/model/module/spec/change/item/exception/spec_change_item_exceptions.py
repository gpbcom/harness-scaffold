from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidSpecChangeItemException(SEInvalidModelException):
    """Exception raised when an invalid SpecChangeItem is provided."""


class SESpecChangeItemInvalidId(SEInvalidSpecChangeItemException):
    """Exception raised when an invalid ``id`` is provided."""


class SESpecChangeItemInvalidText(SEInvalidSpecChangeItemException):
    """Exception raised when an invalid ``text`` is provided."""


class SESpecChangeItemNoHeading(SEInvalidSpecChangeItemException):
    """Exception raised when ``text`` does not start with the heading of the item."""
