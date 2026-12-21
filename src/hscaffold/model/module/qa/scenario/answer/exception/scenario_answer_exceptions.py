from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidScenarioAnswerException(SEInvalidModelException):
    """Exception raised when an invalid ScenarioAnswer is provided."""


class SEScenarioAnswerDuplicateRule(SEInvalidScenarioAnswerException):
    """Exception raised when two rules of an answer have the same name."""


class SEScenarioAnswerEmpty(SEInvalidScenarioAnswerException):
    """Exception raised when an answer holds no rule and no ambiguity."""


class SEScenarioAnswerInvalidAmbiguity(SEInvalidScenarioAnswerException):
    """Exception raised when an invalid ``ambiguity`` is provided."""


class SEScenarioAnswerInvalidRules(SEInvalidScenarioAnswerException):
    """Exception raised when an invalid ``rules`` is provided."""
