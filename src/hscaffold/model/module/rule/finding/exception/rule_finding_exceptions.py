from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRuleFindingException(SEInvalidModelException):
    """Exception raised when an invalid RuleFinding is provided."""


class SERuleFindingInvalidFile(SEInvalidRuleFindingException):
    """Exception raised when an invalid ``file`` is provided."""


class SERuleFindingInvalidKind(SEInvalidRuleFindingException):
    """Exception raised when an invalid ``kind`` is provided."""


class SERuleFindingInvalidLine(SEInvalidRuleFindingException):
    """Exception raised when an invalid ``line`` is provided."""


class SERuleFindingInvalidRuleId(SEInvalidRuleFindingException):
    """Exception raised when an invalid ``rule_id`` is provided."""


class SERuleFindingInvalidSubject(SEInvalidRuleFindingException):
    """Exception raised when an invalid ``subject`` is provided."""
