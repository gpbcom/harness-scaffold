from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidScanMarkerException(SEInvalidModelException):
    """Exception raised when an invalid ScanMarker is provided."""


class SEScanMarkerInvalidFile(SEInvalidScanMarkerException):
    """Exception raised when an invalid ``file`` is provided."""


class SEScanMarkerInvalidHarnessKey(SEInvalidScanMarkerException):
    """Exception raised when an invalid ``harness_key`` is provided."""


class SEScanMarkerInvalidValue(SEInvalidScanMarkerException):
    """Exception raised when an invalid ``value`` is provided."""
