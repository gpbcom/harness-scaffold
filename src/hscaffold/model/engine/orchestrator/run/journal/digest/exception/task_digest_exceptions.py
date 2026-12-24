from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidTaskDigestException(SEInvalidModelException):
    """Exception raised when an invalid TaskDigest is provided."""


class SETaskDigestInvalidDigest(SEInvalidTaskDigestException):
    """Exception raised when an invalid ``digest`` is provided."""


class SETaskDigestInvalidId(SEInvalidTaskDigestException):
    """Exception raised when an invalid ``id`` is provided."""
