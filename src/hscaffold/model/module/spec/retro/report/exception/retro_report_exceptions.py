from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRetroReportException(SEInvalidModelException):
    """Exception raised when an invalid RetroReport is provided."""


class SERetroReportInvalidNotes(SEInvalidRetroReportException):
    """Exception raised when an invalid list of notes is provided."""


class SERetroReportInvalidOwner(SEInvalidRetroReportException):
    """Exception raised when an invalid ``owner`` is provided."""


class SERetroReportInvalidRole(SEInvalidRetroReportException):
    """Exception raised when an invalid ``role`` is provided."""
