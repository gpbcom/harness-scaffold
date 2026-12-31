from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidOverrideReportException(SEInvalidModelException):
    """Exception raised when an invalid OverrideReport is provided."""


class SEOverrideReportInvalidApplied(SEInvalidOverrideReportException):
    """Exception raised when an invalid ``applied`` is provided."""


class SEOverrideReportInvalidLayers(SEInvalidOverrideReportException):
    """Exception raised when an invalid ``layers`` is provided."""


class SEOverrideReportInvalidMerged(SEInvalidOverrideReportException):
    """Exception raised when an invalid ``merged`` is provided."""


class SEOverrideReportInvalidOrphans(SEInvalidOverrideReportException):
    """Exception raised when an invalid ``orphans`` is provided."""


class SEOverrideReportInvalidSkipped(SEInvalidOverrideReportException):
    """Exception raised when an invalid ``skipped`` is provided."""
