from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCoverageRowException(SEInvalidModelException):
    """Exception raised when an invalid CoverageRow is provided."""


class SECoverageRowInvalidCoveredBy(SEInvalidCoverageRowException):
    """Exception raised when an invalid ``covered-by`` is provided."""


class SECoverageRowInvalidGap(SEInvalidCoverageRowException):
    """Exception raised when an invalid ``gap`` is provided."""


class SECoverageRowInvalidGroup(SEInvalidCoverageRowException):
    """Exception raised when an invalid ``group`` is provided."""


class SECoverageRowInvalidSource(SEInvalidCoverageRowException):
    """Exception raised when an invalid ``source`` is provided."""


class SECoverageRowInvalidTopic(SEInvalidCoverageRowException):
    """Exception raised when an invalid ``topic`` is provided."""
