from __future__ import annotations

# First-party imports
from hscaffold.model.core.config.rule.exception import SEInvalidRulesConfigException


class SEInvalidRuleBudgetConfigException(SEInvalidRulesConfigException):
    """Base class of every exception raised while validating ``rules.budget``."""


class SERuleBudgetConfigInvalidIndexBytes(SEInvalidRuleBudgetConfigException):
    """Raised when ``rules.budget.index-bytes`` is not an integer of at least its minimum."""


class SERuleBudgetConfigInvalidReason(SEInvalidRuleBudgetConfigException):
    """Raised when ``rules.budget.reason`` is not a non-blank text."""


class SERuleBudgetConfigInvalidSessionBytes(SEInvalidRuleBudgetConfigException):
    """Raised when ``rules.budget.session-bytes`` is not an integer of at least its minimum."""
