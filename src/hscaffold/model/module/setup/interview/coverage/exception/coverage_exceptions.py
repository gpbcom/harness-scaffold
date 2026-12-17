from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCoverageException(SEInvalidModelException):
    """Exception raised when an invalid Coverage is provided."""


class SECoverageDuplicateRow(SEInvalidCoverageException):
    """Exception raised when two rows have the same topic and the same source."""


class SECoverageInvalidCheckedAgainst(SEInvalidCoverageException):
    """Exception raised when an invalid ``checked-against`` is provided."""


class SECoverageInvalidRows(SEInvalidCoverageException):
    """Exception raised when invalid ``rows`` are provided."""
