from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidSummaryClashException(SEInvalidModelException):
    """Exception raised when an invalid SummaryClash is provided."""


class SESummaryClashInvalidPath(SEInvalidSummaryClashException):
    """Exception raised when an invalid ``path`` is provided."""


class SESummaryClashInvalidSources(SEInvalidSummaryClashException):
    """Exception raised when an invalid ``sources`` is provided."""


class SESummaryClashInvalidSteps(SEInvalidSummaryClashException):
    """Exception raised when an invalid ``steps`` is provided."""
