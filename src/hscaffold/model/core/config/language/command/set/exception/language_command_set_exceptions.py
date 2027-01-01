from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLanguageCommandSetException(SEInvalidModelException):
    """Base class of every exception raised while validating the commands of a ``languages`` entry."""


class SELanguageCommandSetInvalidCommand(SEInvalidLanguageCommandSetException):
    """Raised when one command of the set is neither a command nor a mapping."""
