from __future__ import annotations

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException


class SEInvalidVariantBriefException(SEInvalidModelException):
    """Base class of every exception raised while validating a brief addition of a personal variant."""


class SEVariantBriefInvalidKind(SEInvalidVariantBriefException):
    """Raised when ``kind`` is invalid."""


class SEVariantBriefInvalidText(SEInvalidVariantBriefException):
    """Raised when ``text`` is invalid."""
