from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidScoopArchitectureException(SEInvalidModelException):
    """Base class of every exception raised while validating the architectures of a Scoop manifest."""


class SEScoopArchitectureInvalidX64(SEInvalidScoopArchitectureException):
    """Raised when ``x64`` is invalid."""
