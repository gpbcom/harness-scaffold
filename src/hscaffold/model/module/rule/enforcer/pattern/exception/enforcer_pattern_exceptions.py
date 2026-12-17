from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidEnforcerPatternException(SEInvalidModelException):
    """Exception raised when an invalid EnforcerPattern is provided."""


class SEEnforcerPatternInvalidExpression(SEInvalidEnforcerPatternException):
    """Exception raised when an invalid ``expression`` is provided."""


class SEEnforcerPatternInvalidPresence(SEInvalidEnforcerPatternException):
    """Exception raised when an invalid ``presence`` is provided."""


class SEEnforcerPatternInvalidTarget(SEInvalidEnforcerPatternException):
    """Exception raised when an invalid ``target`` is provided."""
