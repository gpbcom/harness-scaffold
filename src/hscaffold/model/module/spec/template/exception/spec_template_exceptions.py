from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidSpecTemplateException(SEInvalidModelException):
    """Exception raised when an invalid SpecTemplate is provided."""


class SESpecTemplateInvalidFile(SEInvalidSpecTemplateException):
    """Exception raised when an invalid ``file`` is provided."""


class SESpecTemplateInvalidId(SEInvalidSpecTemplateException):
    """Exception raised when an invalid ``id`` is provided."""


class SESpecTemplateInvalidKind(SEInvalidSpecTemplateException):
    """Exception raised when an invalid ``kind`` is provided."""


class SESpecTemplateInvalidRequiredSections(SEInvalidSpecTemplateException):
    """Exception raised when an invalid ``required-sections`` is provided."""


class SESpecTemplateInvalidTarget(SEInvalidSpecTemplateException):
    """Exception raised when an invalid ``target`` is provided."""


class SESpecTemplateInvalidVersion(SEInvalidSpecTemplateException):
    """Exception raised when an invalid ``version`` is provided."""
