from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidFilingSummaryException(SEInvalidModelException):
    """Exception raised when an invalid FilingSummary is provided."""


class SEFilingSummaryCapExceeded(SEInvalidFilingSummaryException):
    """Exception raised when more entries are filed than the ``cap`` allows."""


class SEFilingSummaryCapMismatch(SEInvalidFilingSummaryException):
    """Exception raised when ``cap_reached`` disagrees with the held entries."""


class SEFilingSummaryInvalidCap(SEInvalidFilingSummaryException):
    """Exception raised when an invalid ``cap`` is provided."""


class SEFilingSummaryInvalidCapReached(SEInvalidFilingSummaryException):
    """Exception raised when an invalid ``cap_reached`` is provided."""


class SEFilingSummaryInvalidDryRun(SEInvalidFilingSummaryException):
    """Exception raised when an invalid ``dry_run`` is provided."""


class SEFilingSummaryInvalidEntries(SEInvalidFilingSummaryException):
    """Exception raised when invalid ``entries`` are provided."""


class SEFilingSummaryInvalidInterrupted(SEInvalidFilingSummaryException):
    """Exception raised when an invalid ``interrupted`` is provided."""


class SEFilingSummaryInvalidSink(SEInvalidFilingSummaryException):
    """Exception raised when an invalid ``sink`` is provided."""


class SEFilingSummaryInvalidTool(SEInvalidFilingSummaryException):
    """Exception raised when an invalid ``tool`` is provided."""


class SEFilingSummaryInvalidUnclassified(SEInvalidFilingSummaryException):
    """Exception raised when an invalid ``unclassified`` is provided."""
