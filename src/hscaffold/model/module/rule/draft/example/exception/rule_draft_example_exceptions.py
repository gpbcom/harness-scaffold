from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRuleDraftExampleException(SEInvalidModelException):
    """Exception raised when an invalid RuleDraftExample is provided."""


class SERuleDraftExampleInvalidName(SEInvalidRuleDraftExampleException):
    """Exception raised when an invalid ``name`` is provided."""


class SERuleDraftExampleInvalidText(SEInvalidRuleDraftExampleException):
    """Exception raised when an invalid ``text`` is provided."""
