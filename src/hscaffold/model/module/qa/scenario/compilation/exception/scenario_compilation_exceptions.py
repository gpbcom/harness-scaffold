from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidScenarioCompilationException(SEInvalidModelException):
    """Exception raised when an invalid ScenarioCompilation is provided."""


class SEScenarioCompilationFailedExceeded(SEInvalidScenarioCompilationException):
    """Exception raised when more specifications failed than were attempted."""


class SEScenarioCompilationInvalidAttempted(SEInvalidScenarioCompilationException):
    """Exception raised when an invalid ``attempted`` is provided."""


class SEScenarioCompilationInvalidFailed(SEInvalidScenarioCompilationException):
    """Exception raised when an invalid ``failed`` is provided."""


class SEScenarioCompilationInvalidFindings(SEInvalidScenarioCompilationException):
    """Exception raised when an invalid ``findings`` is provided."""


class SEScenarioCompilationInvalidKept(SEInvalidScenarioCompilationException):
    """Exception raised when an invalid ``kept`` is provided."""


class SEScenarioCompilationInvalidNotYetDelivered(SEInvalidScenarioCompilationException):
    """Exception raised when an invalid ``not-yet-delivered`` is provided."""


class SEScenarioCompilationInvalidRelease(SEInvalidScenarioCompilationException):
    """Exception raised when an invalid ``release`` is provided."""


class SEScenarioCompilationInvalidWritten(SEInvalidScenarioCompilationException):
    """Exception raised when an invalid ``written`` is provided."""
