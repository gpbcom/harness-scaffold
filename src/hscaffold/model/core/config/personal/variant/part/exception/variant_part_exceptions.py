from __future__ import annotations

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException


class SEInvalidVariantPartException(SEInvalidModelException):
    """Base class of every exception raised while validating a part of a personal variant."""


class SEVariantPartInvalidHash(SEInvalidVariantPartException):
    """Raised when ``hash`` is invalid."""


class SEVariantPartInvalidKind(SEInvalidVariantPartException):
    """Raised when ``kind`` is invalid."""


class SEVariantPartInvalidName(SEInvalidVariantPartException):
    """Raised when ``name`` is invalid."""


class SEVariantPartInvalidVersion(SEInvalidVariantPartException):
    """Raised when ``version`` is invalid."""


class SEVariantPartMissingHash(SEInvalidVariantPartException):
    """Raised when an override or a rule has no ``hash``."""


class SEVariantPartMissingVersion(SEInvalidVariantPartException):
    """Raised when a workflow pack has no ``version``."""
