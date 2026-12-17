from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidDiagnosticException(SEInvalidModelException):
    """Exception raised when an invalid Diagnostic is provided."""


class SEDiagnosticInvalidChecks(SEInvalidDiagnosticException):
    """Exception raised when an invalid ``checks`` is provided."""


class SEDiagnosticInvalidEngineVersion(SEInvalidDiagnosticException):
    """Exception raised when an invalid ``engine_version`` is provided."""


class SEDiagnosticInvalidManifests(SEInvalidDiagnosticException):
    """Exception raised when an invalid ``manifests`` is provided."""


class SEDiagnosticInvalidUsageError(SEInvalidDiagnosticException):
    """Exception raised when an invalid ``usage_error`` is provided."""


class SEDiagnosticInvalidUsageFix(SEInvalidDiagnosticException):
    """Exception raised when an invalid ``usage_fix`` is provided."""
