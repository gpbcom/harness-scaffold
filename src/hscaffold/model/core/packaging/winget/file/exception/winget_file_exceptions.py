from __future__ import annotations

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException


class SEInvalidWingetFileException(SEInvalidModelException):
    """Base class of every exception raised while validating a winget manifest file."""


class SEWingetFileInvalidName(SEInvalidWingetFileException):
    """Raised when ``name`` is invalid."""


class SEWingetFileInvalidText(SEInvalidWingetFileException):
    """Raised when ``text`` is invalid."""
