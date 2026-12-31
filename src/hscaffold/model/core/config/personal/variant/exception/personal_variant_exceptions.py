from __future__ import annotations

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException


class SEInvalidPersonalVariantException(SEInvalidModelException):
    """Base class of every exception raised while validating a resolved personal variant."""


class SEPersonalVariantInvalidBriefs(SEInvalidPersonalVariantException):
    """Raised when ``briefs`` is invalid."""


class SEPersonalVariantInvalidPack(SEInvalidPersonalVariantException):
    """Raised when ``pack`` is invalid."""


class SEPersonalVariantInvalidParts(SEInvalidPersonalVariantException):
    """Raised when ``parts`` is invalid."""
