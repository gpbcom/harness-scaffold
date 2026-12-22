from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidGenerationVerdictException(SEInvalidModelException):
    """Exception raised when an invalid GenerationVerdict is provided."""


class SEGenerationVerdictInconsistent(SEInvalidGenerationVerdictException):
    """Exception raised when an accepted page lists unsourced statements."""


class SEGenerationVerdictInvalidAccepted(SEInvalidGenerationVerdictException):
    """Exception raised when an invalid ``accepted`` is provided."""


class SEGenerationVerdictInvalidPath(SEInvalidGenerationVerdictException):
    """Exception raised when an invalid ``path`` is provided."""


class SEGenerationVerdictInvalidUnsourced(SEInvalidGenerationVerdictException):
    """Exception raised when an invalid ``unsourced`` is provided."""
