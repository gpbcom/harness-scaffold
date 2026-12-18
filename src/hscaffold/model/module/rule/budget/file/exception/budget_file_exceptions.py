from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidBudgetFileException(SEInvalidModelException):
    """Exception raised when an invalid BudgetFile is provided."""


class SEBudgetFileInvalidPath(SEInvalidBudgetFileException):
    """Exception raised when an invalid ``path`` is provided."""


class SEBudgetFileInvalidSizeBytes(SEInvalidBudgetFileException):
    """Exception raised when an invalid ``size_bytes`` is provided."""
