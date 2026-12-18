from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRuleDefinitionException(SEInvalidModelException):
    """Exception raised when an invalid RuleDefinition is provided."""


class SERuleDefinitionInvalidBacklog(SEInvalidRuleDefinitionException):
    """Exception raised when an invalid ``backlog`` is provided."""


class SERuleDefinitionInvalidEnforcers(SEInvalidRuleDefinitionException):
    """Exception raised when an invalid ``enforcers`` is provided."""


class SERuleDefinitionInvalidExamples(SEInvalidRuleDefinitionException):
    """Exception raised when an invalid ``examples`` is provided."""


class SERuleDefinitionInvalidId(SEInvalidRuleDefinitionException):
    """Exception raised when an invalid ``id`` is provided."""


class SERuleDefinitionInvalidScope(SEInvalidRuleDefinitionException):
    """Exception raised when an invalid ``scope`` is provided."""


class SERuleDefinitionInvalidSeverity(SEInvalidRuleDefinitionException):
    """Exception raised when an invalid ``severity`` is provided."""
