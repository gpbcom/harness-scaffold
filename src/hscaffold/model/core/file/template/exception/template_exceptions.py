from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidTemplateException(SEInvalidModelException):
    """Exception raised when an invalid Template is provided."""


class SETemplateInvalidId(SEInvalidTemplateException):
    """Exception raised when an invalid ``id`` is provided."""


class SETemplateInvalidPath(SEInvalidTemplateException):
    """Exception raised when an invalid ``path`` is provided."""


class SETemplateInvalidVersion(SEInvalidTemplateException):
    """Exception raised when an invalid ``version`` is provided."""
