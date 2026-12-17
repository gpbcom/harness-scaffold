from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCheckResultException(SEInvalidModelException):
    """Base class of every exception raised while validating a check result."""


class SECheckResultInvalidDetail(SEInvalidCheckResultException):
    """Raised when the ``detail`` of a check result is invalid."""


class SECheckResultInvalidName(SEInvalidCheckResultException):
    """Raised when the ``name`` of a check result is invalid."""


class SECheckResultInvalidRequired(SEInvalidCheckResultException):
    """Raised when the ``required`` flag of a check result is invalid."""


class SECheckResultInvalidStatus(SEInvalidCheckResultException):
    """Raised when the ``status`` of a check result is invalid."""
