from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRuleDraftException(SEInvalidModelException):
    """Exception raised when an invalid RuleDraft is provided."""


class SERuleDraftInvalidEnforcers(SEInvalidRuleDraftException):
    """Exception raised when an invalid ``enforcers`` is provided."""


class SERuleDraftInvalidExample(SEInvalidRuleDraftException):
    """Exception raised when an invalid ``broken`` or ``clean`` example is provided."""


class SERuleDraftInvalidScope(SEInvalidRuleDraftException):
    """Exception raised when an invalid ``scope`` is provided."""


class SERuleDraftInvalidSeverity(SEInvalidRuleDraftException):
    """Exception raised when an invalid ``severity`` is provided."""


class SERuleDraftInvalidText(SEInvalidRuleDraftException):
    """Exception raised when an invalid ``statement``, ``why`` or ``check`` is provided."""


class SERuleDraftInvalidTitle(SEInvalidRuleDraftException):
    """Exception raised when an invalid ``title`` is provided."""
