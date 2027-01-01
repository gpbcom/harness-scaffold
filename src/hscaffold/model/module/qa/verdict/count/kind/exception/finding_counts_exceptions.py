from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidFindingCountsException(SEInvalidModelException):
    """Exception raised when an invalid FindingCounts is provided."""


class SEFindingCountsInvalidCounts(SEInvalidFindingCountsException):
    """Exception raised when the counts of a finding kind are invalid."""
