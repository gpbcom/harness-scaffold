from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidReportDoctorException(SEInvalidModelException):
    """Exception raised when an invalid ReportDoctor is provided."""


class SEReportDoctorInvalidFailing(SEInvalidReportDoctorException):
    """Exception raised when an invalid ``failing`` is provided."""


class SEReportDoctorInvalidPassed(SEInvalidReportDoctorException):
    """Exception raised when an invalid ``passed`` is provided."""


class SEReportDoctorInvalidProblems(SEInvalidReportDoctorException):
    """Exception raised when an invalid ``problems`` is provided."""


class SEReportDoctorInvalidWarnings(SEInvalidReportDoctorException):
    """Exception raised when an invalid ``warnings`` is provided."""
