from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidReportScanException(SEInvalidModelException):
    """Exception raised when an invalid ReportScan is provided."""


class SEReportScanInvalidAiTools(SEInvalidReportScanException):
    """Exception raised when an invalid ``ai_tools`` is provided."""


class SEReportScanInvalidCiFiles(SEInvalidReportScanException):
    """Exception raised when an invalid ``ci_files`` is provided."""


class SEReportScanInvalidFrontEnds(SEInvalidReportScanException):
    """Exception raised when an invalid ``front_ends`` is provided."""


class SEReportScanInvalidGitHost(SEInvalidReportScanException):
    """Exception raised when an invalid ``git_host`` is provided."""


class SEReportScanInvalidLanguages(SEInvalidReportScanException):
    """Exception raised when an invalid ``languages`` is provided."""


class SEReportScanInvalidPackageManagers(SEInvalidReportScanException):
    """Exception raised when an invalid ``package_managers`` is provided."""


class SEReportScanInvalidSpecifications(SEInvalidReportScanException):
    """Exception raised when an invalid ``specifications`` is provided."""
