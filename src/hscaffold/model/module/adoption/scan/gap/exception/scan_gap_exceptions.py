from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidScanGapException(SEInvalidModelException):
    """Exception raised when an invalid ScanGap is provided."""


class SEScanGapInvalidKind(SEInvalidScanGapException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEScanGapInvalidPart(SEInvalidScanGapException):
    """Exception raised when an invalid ``part`` is provided."""


class SEScanGapInvalidReason(SEInvalidScanGapException):
    """Exception raised when an invalid ``reason`` is provided."""


class SEScanGapInvalidSubject(SEInvalidScanGapException):
    """Exception raised when an invalid ``subject`` is provided."""
