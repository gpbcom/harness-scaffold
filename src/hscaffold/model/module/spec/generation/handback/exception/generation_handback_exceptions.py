from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidGenerationHandbackException(SEInvalidModelException):
    """Exception raised when an invalid GenerationHandback is provided."""
