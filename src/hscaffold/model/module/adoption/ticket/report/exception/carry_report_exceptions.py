from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCarryReportException(SEInvalidModelException):
    """Exception raised when an invalid CarryReport is provided."""


class SECarryReportInvalidBackupFolder(SEInvalidCarryReportException):
    """Exception raised when an invalid ``backup_folder`` is provided."""


class SECarryReportInvalidCarried(SEInvalidCarryReportException):
    """Exception raised when an invalid ``carried`` is provided."""


class SECarryReportInvalidDurationMs(SEInvalidCarryReportException):
    """Exception raised when an invalid ``duration_ms`` is provided."""


class SECarryReportInvalidSkipped(SEInvalidCarryReportException):
    """Exception raised when an invalid ``skipped`` is provided."""
