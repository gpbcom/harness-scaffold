from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidConventionEvidenceException(SEInvalidModelException):
    """Exception raised when an invalid ConventionEvidence is provided."""


class SEConventionEvidenceInvalidLine(SEInvalidConventionEvidenceException):
    """Exception raised when an invalid ``line`` is provided."""


class SEConventionEvidenceInvalidPath(SEInvalidConventionEvidenceException):
    """Exception raised when an invalid ``path`` is provided."""
