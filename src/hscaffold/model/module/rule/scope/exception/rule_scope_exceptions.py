from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRuleScopeException(SEInvalidModelException):
    """Exception raised when an invalid RuleScope is provided."""


class SERuleScopeInvalidLanguages(SEInvalidRuleScopeException):
    """Exception raised when an invalid ``languages`` is provided."""


class SERuleScopeInvalidPaths(SEInvalidRuleScopeException):
    """Exception raised when an invalid ``paths`` is provided."""
