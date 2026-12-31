from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidExtensionMergeException(SEInvalidModelException):
    """Exception raised when an invalid ExtensionMerge is provided."""


class SEExtensionMergeInvalidVersion(SEInvalidExtensionMergeException):
    """Exception raised when an invalid ``version`` is provided."""
