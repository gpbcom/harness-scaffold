from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRuleEnforcementException(SEInvalidModelException):
    """Exception raised when an invalid RuleEnforcement is provided."""


class SERuleEnforcementInvalidEnforcers(SEInvalidRuleEnforcementException):
    """Exception raised when an invalid ``enforcers`` is provided."""


class SERuleEnforcementInvalidRuleId(SEInvalidRuleEnforcementException):
    """Exception raised when an invalid ``rule_id`` is provided."""
