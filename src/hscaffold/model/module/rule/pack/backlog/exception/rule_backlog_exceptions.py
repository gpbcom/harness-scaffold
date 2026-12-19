from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRuleBacklogException(SEInvalidModelException):
    """Exception raised when an invalid RuleBacklog is provided."""


class SERuleBacklogInvalidFiles(SEInvalidRuleBacklogException):
    """Exception raised when an invalid ``files`` is provided."""


class SERuleBacklogInvalidRule(SEInvalidRuleBacklogException):
    """Exception raised when an invalid ``rule`` is provided."""
