from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidProgressReportException(SEInvalidModelException):
    """Exception raised when an invalid ProgressReport is provided."""


class SEProgressReportInvalidLimits(SEInvalidProgressReportException):
    """Exception raised when an invalid ``limits`` is provided."""


class SEProgressReportInvalidMachine(SEInvalidProgressReportException):
    """Exception raised when an invalid ``machine`` is provided."""


class SEProgressReportInvalidNumber(SEInvalidProgressReportException):
    """Exception raised when an invalid ``number`` is provided."""


class SEProgressReportInvalidReach(SEInvalidProgressReportException):
    """Exception raised when an invalid ``reach`` is provided."""


class SEProgressReportInvalidSnapshot(SEInvalidProgressReportException):
    """Exception raised when an invalid ``snapshot`` is provided."""
