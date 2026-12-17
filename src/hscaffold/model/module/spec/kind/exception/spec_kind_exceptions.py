from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidSpecKindException(SEInvalidModelException):
    """Exception raised when an invalid SpecKind is provided."""


class SESpecKindInvalidCode(SEInvalidSpecKindException):
    """Exception raised when an invalid ``code`` is provided."""


class SESpecKindInvalidDigits(SEInvalidSpecKindException):
    """Exception raised when an invalid ``digits`` is provided."""


class SESpecKindInvalidFolder(SEInvalidSpecKindException):
    """Exception raised when an invalid ``folder`` is provided."""


class SESpecKindInvalidIcon(SEInvalidSpecKindException):
    """Exception raised when an invalid ``icon`` is provided."""


class SESpecKindInvalidOwner(SEInvalidSpecKindException):
    """Exception raised when an invalid ``owner`` is provided."""


class SESpecKindInvalidPrefix(SEInvalidSpecKindException):
    """Exception raised when an invalid ``prefix`` is provided."""


class SESpecKindInvalidSection(SEInvalidSpecKindException):
    """Exception raised when an invalid ``section`` is provided."""


class SESpecKindInvalidTemplate(SEInvalidSpecKindException):
    """Exception raised when an invalid ``template`` is provided."""
