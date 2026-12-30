from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCallUsageException(SEInvalidModelException):
    """Exception raised when an invalid CallUsage is provided."""


class SECallUsageInvalidCost(SEInvalidCallUsageException):
    """Exception raised when an invalid ``cost`` is provided."""


class SECallUsageInvalidTokens(SEInvalidCallUsageException):
    """Exception raised when an invalid ``tokens`` is provided."""
