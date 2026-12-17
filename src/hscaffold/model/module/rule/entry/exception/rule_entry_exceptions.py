from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRuleEntryException(SEInvalidModelException):
    """Exception raised when an invalid RuleEntry is provided."""


class SERuleEntryInvalidId(SEInvalidRuleEntryException):
    """Exception raised when an invalid ``id`` is provided."""


class SERuleEntryInvalidLine(SEInvalidRuleEntryException):
    """Exception raised when an invalid ``line`` is provided."""


class SERuleEntryInvalidRetired(SEInvalidRuleEntryException):
    """Exception raised when an invalid ``retired`` is provided."""


class SERuleEntryInvalidStatement(SEInvalidRuleEntryException):
    """Exception raised when an invalid ``statement`` is provided."""


class SERuleEntryInvalidTitle(SEInvalidRuleEntryException):
    """Exception raised when an invalid ``title`` is provided."""
