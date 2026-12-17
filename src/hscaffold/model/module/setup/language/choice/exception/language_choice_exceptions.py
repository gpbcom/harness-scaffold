from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLanguageChoiceException(SEInvalidModelException):
    """Base class of every exception raised while validating a language choice."""


class SELanguageChoiceInvalidEntry(SEInvalidLanguageChoiceException):
    """Raised when a language entry is neither a string nor a mapping."""


class SELanguageChoiceInvalidId(SEInvalidLanguageChoiceException):
    """Raised when the ``id`` of a language choice is invalid."""


class SELanguageChoiceInvalidToolchain(SEInvalidLanguageChoiceException):
    """Raised when the ``toolchain`` of a language choice is invalid."""
