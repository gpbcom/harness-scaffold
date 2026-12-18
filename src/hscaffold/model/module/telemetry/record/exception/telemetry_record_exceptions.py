from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidTelemetryRecordException(SEInvalidModelException):
    """Exception raised when an invalid TelemetryRecord is provided."""


class SETelemetryRecordInvalidConsent(SEInvalidTelemetryRecordException):
    """Exception raised when an invalid ``consent`` is provided."""


class SETelemetryRecordInvalidEvents(SEInvalidTelemetryRecordException):
    """Exception raised when invalid ``events`` are provided."""
