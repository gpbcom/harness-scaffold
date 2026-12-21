from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidScenarioRuleAnswerException(SEInvalidModelException):
    """Exception raised when an invalid ScenarioRuleAnswer is provided."""


class SEScenarioRuleAnswerInvalidForbids(SEInvalidScenarioRuleAnswerException):
    """Exception raised when an invalid ``forbids`` is provided."""


class SEScenarioRuleAnswerInvalidNegative(SEInvalidScenarioRuleAnswerException):
    """Exception raised when an invalid ``negative`` is provided."""


class SEScenarioRuleAnswerInvalidPositive(SEInvalidScenarioRuleAnswerException):
    """Exception raised when an invalid ``positive`` is provided."""


class SEScenarioRuleAnswerInvalidRule(SEInvalidScenarioRuleAnswerException):
    """Exception raised when an invalid ``rule`` is provided."""


class SEScenarioRuleAnswerNoNegative(SEInvalidScenarioRuleAnswerException):
    """Exception raised when a rule that forbids an action has no negative scenario."""
