from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidReportCountException(SEInvalidModelException):
    """Exception raised when an invalid ReportCount is provided."""


class SEReportCountInvalidByOrigin(SEInvalidReportCountException):
    """Exception raised when an invalid ``by_origin`` is provided."""


class SEReportCountInvalidByStatus(SEInvalidReportCountException):
    """Exception raised when an invalid ``by_status`` is provided."""
