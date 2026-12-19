from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRulePackException(SEInvalidModelException):
    """Exception raised when an invalid RulePack is provided."""


class SERulePackInvalidName(SEInvalidRulePackException):
    """Exception raised when an invalid ``name`` is provided."""


class SERulePackInvalidOff(SEInvalidRulePackException):
    """Exception raised when an invalid ``off`` is provided."""


class SERulePackInvalidRules(SEInvalidRulePackException):
    """Exception raised when an invalid ``rules`` is provided."""


class SERulePackInvalidSignature(SEInvalidRulePackException):
    """Exception raised when an invalid ``signature`` is provided."""


class SERulePackInvalidSource(SEInvalidRulePackException):
    """Exception raised when an invalid ``source`` is provided."""


class SERulePackInvalidVersion(SEInvalidRulePackException):
    """Exception raised when an invalid ``version`` is provided."""


class SERulePackRuleOnAndOff(SEInvalidRulePackException):
    """Exception raised when a rule is both on and off."""
