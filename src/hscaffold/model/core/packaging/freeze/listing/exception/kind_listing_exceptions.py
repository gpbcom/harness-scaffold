from __future__ import annotations

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException


class SEInvalidKindListingException(SEInvalidModelException):
    """Base class of every exception raised while validating a kind listing."""


class SEKindListingInvalidKind(SEInvalidKindListingException):
    """Raised when ``kind`` is invalid."""


class SEKindListingInvalidNames(SEInvalidKindListingException):
    """Raised when ``names`` is invalid."""
