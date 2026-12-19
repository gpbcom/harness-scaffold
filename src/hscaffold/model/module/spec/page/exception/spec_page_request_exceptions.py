from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidSpecPageRequestException(SEInvalidModelException):
    """Exception raised when an invalid SpecPageRequest is provided."""


class SESpecPageRequestInvalidKind(SEInvalidSpecPageRequestException):
    """Exception raised when an invalid ``kind`` is provided."""


class SESpecPageRequestInvalidOwner(SEInvalidSpecPageRequestException):
    """Exception raised when an invalid ``owner`` is provided."""


class SESpecPageRequestInvalidTitle(SEInvalidSpecPageRequestException):
    """Exception raised when an invalid ``title`` is provided."""


class SESpecPageRequestInvalidVariant(SEInvalidSpecPageRequestException):
    """Exception raised when an invalid ``variant`` is provided."""
