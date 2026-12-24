from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidInferredConventionException(SEInvalidModelException):
    """Exception raised when an invalid InferredConvention is provided."""


class SEInferredConventionInvalidEvidence(SEInvalidInferredConventionException):
    """Exception raised when an invalid ``evidence`` is provided."""


class SEInferredConventionInvalidReason(SEInvalidInferredConventionException):
    """Exception raised when an invalid ``reason`` is provided."""


class SEInferredConventionInvalidStatement(SEInvalidInferredConventionException):
    """Exception raised when an invalid ``statement`` is provided."""


class SEInferredConventionInvalidStatus(SEInvalidInferredConventionException):
    """Exception raised when an invalid ``status`` is provided."""
