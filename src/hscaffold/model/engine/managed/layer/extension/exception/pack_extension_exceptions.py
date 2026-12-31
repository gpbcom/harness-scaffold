from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPackExtensionException(SEInvalidModelException):
    """Exception raised when an invalid PackExtension is provided."""


class SEPackExtensionDuplicateChange(SEInvalidPackExtensionException):
    """Exception raised when two changes have one key."""


class SEPackExtensionInvalidBase(SEInvalidPackExtensionException):
    """Exception raised when an invalid ``base`` is provided."""


class SEPackExtensionInvalidChanges(SEInvalidPackExtensionException):
    """Exception raised when an invalid ``changes`` is provided."""


class SEPackExtensionInvalidEngine(SEInvalidPackExtensionException):
    """Exception raised when an invalid ``engine`` is provided."""


class SEPackExtensionInvalidExtends(SEInvalidPackExtensionException):
    """Exception raised when an invalid ``extends`` is provided."""


class SEPackExtensionInvalidName(SEInvalidPackExtensionException):
    """Exception raised when an invalid ``name`` is provided."""


class SEPackExtensionInvalidVersion(SEInvalidPackExtensionException):
    """Exception raised when an invalid ``version`` is provided."""
