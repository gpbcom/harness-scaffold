from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidTelemetryEventException(SEInvalidModelException):
    """Exception raised when an invalid TelemetryEvent is provided."""


class SETelemetryEventInvalidCommand(SEInvalidTelemetryEventException):
    """Exception raised when an invalid ``command`` is provided."""


class SETelemetryEventInvalidOutcome(SEInvalidTelemetryEventException):
    """Exception raised when an invalid ``outcome`` is provided."""


class SETelemetryEventInvalidSystem(SEInvalidTelemetryEventException):
    """Exception raised when an invalid ``system`` is provided."""


class SETelemetryEventInvalidVersion(SEInvalidTelemetryEventException):
    """Exception raised when an invalid ``version`` is provided."""
