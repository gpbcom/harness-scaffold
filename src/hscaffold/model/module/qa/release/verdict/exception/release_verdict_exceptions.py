from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidReleaseVerdictException(SEInvalidModelException):
    """Exception raised when an invalid ReleaseVerdict is provided."""


class SEReleaseVerdictInvalidReport(SEInvalidReleaseVerdictException):
    """Exception raised when an invalid ``report`` is provided."""
