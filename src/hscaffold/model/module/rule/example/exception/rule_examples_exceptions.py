from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRuleExamplesException(SEInvalidModelException):
    """Exception raised when an invalid RuleExamples is provided."""


class SERuleExamplesInvalidBroken(SEInvalidRuleExamplesException):
    """Exception raised when an invalid ``broken`` is provided."""


class SERuleExamplesInvalidClean(SEInvalidRuleExamplesException):
    """Exception raised when an invalid ``clean`` is provided."""


class SERuleExamplesSamePath(SEInvalidRuleExamplesException):
    """Exception raised when ``broken`` and ``clean`` are the same path."""
