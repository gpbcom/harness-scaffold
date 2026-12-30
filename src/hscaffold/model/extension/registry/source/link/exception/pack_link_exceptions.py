from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPackLinkException(SEInvalidModelException):
    """Exception raised when an invalid PackLink is provided."""


class SEPackLinkInvalidUrl(SEInvalidPackLinkException):
    """Exception raised when an invalid ``url`` is provided."""
