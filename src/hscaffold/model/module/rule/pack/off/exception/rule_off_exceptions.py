from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRuleOffException(SEInvalidModelException):
    """Exception raised when an invalid RuleOff is provided."""


class SERuleOffInvalidReason(SEInvalidRuleOffException):
    """Exception raised when an invalid ``reason`` is provided."""


class SERuleOffInvalidRule(SEInvalidRuleOffException):
    """Exception raised when an invalid ``rule`` is provided."""
