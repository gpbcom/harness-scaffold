from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidScopeRootsException(SEInvalidModelException):
    """Exception raised when an invalid ScopeRoots is provided."""


class SEScopeRootsInvalidHome(SEInvalidScopeRootsException):
    """Exception raised when an invalid ``home`` is provided."""


class SEScopeRootsInvalidProject(SEInvalidScopeRootsException):
    """Exception raised when an invalid ``project`` is provided."""
