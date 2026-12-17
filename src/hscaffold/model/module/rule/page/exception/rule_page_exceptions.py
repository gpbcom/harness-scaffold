from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRulePageException(SEInvalidModelException):
    """Exception raised when an invalid RulePage is provided."""


class SERulePageInvalidCheck(SEInvalidRulePageException):
    """Exception raised when an invalid ``check`` is provided."""


class SERulePageInvalidId(SEInvalidRulePageException):
    """Exception raised when an invalid ``id`` is provided."""


class SERulePageInvalidRule(SEInvalidRulePageException):
    """Exception raised when an invalid ``rule`` is provided."""


class SERulePageInvalidTitle(SEInvalidRulePageException):
    """Exception raised when an invalid ``title`` is provided."""


class SERulePageInvalidWhy(SEInvalidRulePageException):
    """Exception raised when an invalid ``why`` is provided."""
