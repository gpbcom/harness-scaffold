from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidDiagnosticManifestsException(SEInvalidModelException):
    """Exception raised when an invalid DiagnosticManifests is provided."""


class SEDiagnosticManifestsInvalidPath(SEInvalidDiagnosticManifestsException):
    """Exception raised when an invalid ``project`` or ``global`` path is provided."""
