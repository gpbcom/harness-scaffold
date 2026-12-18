from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidVerdictCoverageException(SEInvalidModelException):
    """Exception raised when an invalid VerdictCoverage is provided."""


class SEVerdictCoverageExceeded(SEInvalidVerdictCoverageException):
    """Exception raised when ``covered`` is above ``delivered``."""


class SEVerdictCoverageInvalidCovered(SEInvalidVerdictCoverageException):
    """Exception raised when an invalid ``covered`` is provided."""


class SEVerdictCoverageInvalidDelivered(SEInvalidVerdictCoverageException):
    """Exception raised when an invalid ``delivered`` is provided."""
