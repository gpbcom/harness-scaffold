from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidScanFindingException(SEInvalidModelException):
    """Exception raised when an invalid ScanFinding is provided."""


class SEScanFindingInvalidHarnessKey(SEInvalidScanFindingException):
    """Exception raised when an invalid ``harness_key`` is provided."""


class SEScanFindingInvalidSource(SEInvalidScanFindingException):
    """Exception raised when an invalid ``source`` is provided."""


class SEScanFindingInvalidValue(SEInvalidScanFindingException):
    """Exception raised when an invalid ``value`` is provided."""
