from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidDoneReportException(SEInvalidModelException):
    """Exception raised when an invalid DoneReport is provided."""


class SEDoneReportInvalidBase(SEInvalidDoneReportException):
    """Exception raised when an invalid ``base`` is provided."""


class SEDoneReportInvalidChanged(SEInvalidDoneReportException):
    """Exception raised when an invalid ``changed`` is provided."""


class SEDoneReportInvalidReused(SEInvalidDoneReportException):
    """Exception raised when an invalid ``reused`` is provided."""


class SEDoneReportInvalidTicket(SEInvalidDoneReportException):
    """Exception raised when an invalid ``ticket`` is provided."""


class SEDoneReportInvalidVerdicts(SEInvalidDoneReportException):
    """Exception raised when an invalid ``verdicts`` is provided."""
