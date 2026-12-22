from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidIssueFormReportException(SEInvalidModelException):
    """Exception raised when an invalid IssueFormReport is provided."""


class SEIssueFormReportInvalidHost(SEInvalidIssueFormReportException):
    """Exception raised when an invalid ``host`` is provided."""


class SEIssueFormReportInvalidPaths(SEInvalidIssueFormReportException):
    """Exception raised when invalid ``paths`` are provided."""


class SEIssueFormReportInvalidSkipped(SEInvalidIssueFormReportException):
    """Exception raised when an invalid ``skipped`` is provided."""
