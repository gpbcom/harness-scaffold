from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidReportBackupException(SEInvalidModelException):
    """Exception raised when an invalid ReportBackup is provided."""


class SEReportBackupInvalidBackup(SEInvalidReportBackupException):
    """Exception raised when an invalid ``backup`` is provided."""


class SEReportBackupInvalidOriginal(SEInvalidReportBackupException):
    """Exception raised when an invalid ``original`` is provided."""


class SEReportBackupInvalidSha256(SEInvalidReportBackupException):
    """Exception raised when an invalid ``sha256`` is provided."""
