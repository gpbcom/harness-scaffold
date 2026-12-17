from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidDriftReportException(SEInvalidModelException):
    """Exception raised when an invalid DriftReport is provided."""


class SEDriftReportInvalidFindings(SEInvalidDriftReportException):
    """Exception raised when an invalid ``findings`` is provided."""
