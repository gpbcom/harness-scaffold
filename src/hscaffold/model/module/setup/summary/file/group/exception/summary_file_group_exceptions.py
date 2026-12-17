from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidSummaryFileGroupException(SEInvalidModelException):
    """Exception raised when an invalid SummaryFileGroup is provided."""


class SESummaryFileGroupInvalidKind(SEInvalidSummaryFileGroupException):
    """Exception raised when an invalid ``kind`` is provided."""


class SESummaryFileGroupInvalidPaths(SEInvalidSummaryFileGroupException):
    """Exception raised when an invalid ``paths`` is provided."""


class SESummaryFileGroupInvalidSource(SEInvalidSummaryFileGroupException):
    """Exception raised when an invalid ``source`` is provided."""


class SESummaryFileGroupInvalidStep(SEInvalidSummaryFileGroupException):
    """Exception raised when an invalid ``step`` is provided."""
