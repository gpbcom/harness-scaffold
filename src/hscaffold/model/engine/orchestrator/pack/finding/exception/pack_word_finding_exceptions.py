from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPackWordFindingException(SEInvalidModelException):
    """Base class of every exception raised while validating a word found in a pack."""


class SEPackWordFindingInvalidLine(SEInvalidPackWordFindingException):
    """Raised when the ``line`` of a word found in a pack is invalid."""


class SEPackWordFindingInvalidPack(SEInvalidPackWordFindingException):
    """Raised when the ``pack`` of a word found in a pack is invalid."""


class SEPackWordFindingInvalidWord(SEInvalidPackWordFindingException):
    """Raised when the ``word`` of a word found in a pack is invalid."""
