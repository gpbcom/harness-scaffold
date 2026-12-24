from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidFileDigestException(SEInvalidModelException):
    """Exception raised when an invalid FileDigest is provided."""


class SEFileDigestInvalidPath(SEInvalidFileDigestException):
    """Exception raised when an invalid ``path`` is provided."""


class SEFileDigestInvalidSha256(SEInvalidFileDigestException):
    """Exception raised when an invalid ``sha256`` is provided."""
