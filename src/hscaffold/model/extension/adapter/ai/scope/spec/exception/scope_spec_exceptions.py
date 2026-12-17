from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidScopeSpecException(SEInvalidModelException):
    """Exception raised when an invalid ScopeSpec is provided."""


class SEScopeSpecInvalidKinds(SEInvalidScopeSpecException):
    """Exception raised when an invalid ``kinds`` is provided."""


class SEScopeSpecInvalidName(SEInvalidScopeSpecException):
    """Exception raised when an invalid ``name`` is provided."""


class SEScopeSpecInvalidRoot(SEInvalidScopeSpecException):
    """Exception raised when an invalid ``root`` is provided."""


class SEScopeSpecRepositoryOnlyKind(SEInvalidScopeSpecException):
    """Exception raised when a global scope holds a kind that belongs to one repository."""
