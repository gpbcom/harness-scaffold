from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidDoctorCheckException(SEInvalidModelException):
    """Exception raised when an invalid DoctorCheck is provided."""


class SEDoctorCheckInvalidDetail(SEInvalidDoctorCheckException):
    """Exception raised when an invalid ``detail`` is provided."""


class SEDoctorCheckInvalidFix(SEInvalidDoctorCheckException):
    """Exception raised when an invalid ``fix`` is provided."""


class SEDoctorCheckInvalidSection(SEInvalidDoctorCheckException):
    """Exception raised when an invalid ``section`` is provided."""


class SEDoctorCheckInvalidStatus(SEInvalidDoctorCheckException):
    """Exception raised when an invalid ``status`` is provided."""


class SEDoctorCheckInvalidSubject(SEInvalidDoctorCheckException):
    """Exception raised when an invalid ``subject`` is provided."""
