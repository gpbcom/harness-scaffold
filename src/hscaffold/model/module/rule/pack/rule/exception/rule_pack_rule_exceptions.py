from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRulePackRuleException(SEInvalidModelException):
    """Exception raised when an invalid RulePackRule is provided."""


class SERulePackRuleIdMismatch(SEInvalidRulePackRuleException):
    """Exception raised when the entry and the definition have two different ids."""


class SERulePackRuleInvalidDefinition(SEInvalidRulePackRuleException):
    """Exception raised when an invalid ``definition`` is provided."""


class SERulePackRuleInvalidEntry(SEInvalidRulePackRuleException):
    """Exception raised when an invalid ``entry`` is provided."""


class SERulePackRuleInvalidPage(SEInvalidRulePackRuleException):
    """Exception raised when an invalid ``page`` is provided."""
