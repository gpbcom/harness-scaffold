from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidNotionPropertyException(SEInvalidModelException):
    """Exception raised when an invalid NotionProperty is provided."""


class SENotionPropertyInvalidKind(SEInvalidNotionPropertyException):
    """Exception raised when an invalid ``kind`` is provided."""


class SENotionPropertyInvalidName(SEInvalidNotionPropertyException):
    """Exception raised when an invalid ``name`` is provided."""


class SENotionPropertyInvalidValues(SEInvalidNotionPropertyException):
    """Exception raised when an invalid ``values`` is provided."""
