from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidDocumentIconException(SEInvalidModelException):
    """Exception raised when an invalid DocumentIcon is provided."""


class SEDocumentIconInvalidGroup(SEInvalidDocumentIconException):
    """Exception raised when an invalid ``group`` is provided."""


class SEDocumentIconInvalidIcon(SEInvalidDocumentIconException):
    """Exception raised when an invalid ``icon`` is provided."""


class SEDocumentIconInvalidName(SEInvalidDocumentIconException):
    """Exception raised when an invalid ``name`` is provided."""


class SEDocumentIconInvalidWords(SEInvalidDocumentIconException):
    """Exception raised when invalid ``words`` are provided."""
