from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidBudgetMeasureException(SEInvalidModelException):
    """Exception raised when an invalid BudgetMeasure is provided."""


class SEBudgetMeasureInvalidCaps(SEInvalidBudgetMeasureException):
    """Exception raised when an invalid ``caps`` is provided."""


class SEBudgetMeasureInvalidFiles(SEInvalidBudgetMeasureException):
    """Exception raised when an invalid ``files`` is provided."""


class SEBudgetMeasureInvalidFindings(SEInvalidBudgetMeasureException):
    """Exception raised when an invalid ``findings`` is provided."""


class SEBudgetMeasureInvalidIndexPath(SEInvalidBudgetMeasureException):
    """Exception raised when an invalid ``index_path`` is provided."""


class SEBudgetMeasureInvalidLimits(SEInvalidBudgetMeasureException):
    """Exception raised when an invalid ``limits`` is provided."""
