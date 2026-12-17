from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidGapChangeException(SEInvalidModelException):
    """Exception raised when an invalid GapChange is provided."""


class SEGapChangeInvalidFixPaths(SEInvalidGapChangeException):
    """Exception raised when an invalid ``fix_paths`` is provided."""


class SEGapChangeInvalidRuleIds(SEInvalidGapChangeException):
    """Exception raised when an invalid ``rule_ids`` is provided."""


class SEGapChangeInvalidTestPaths(SEInvalidGapChangeException):
    """Exception raised when an invalid ``test_paths`` is provided."""


class SEGapChangeInvalidTestsPassingWithoutFix(SEInvalidGapChangeException):
    """Exception raised when an invalid ``tests_passing_without_fix`` is provided."""
