from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidOverrideException(SEInvalidModelException):
    """Exception raised when an invalid Override is provided."""


class SEOverrideInvalidContent(SEInvalidOverrideException):
    """Exception raised when an invalid ``content`` is provided."""


class SEOverrideInvalidMode(SEInvalidOverrideException):
    """Exception raised when an invalid ``mode`` is provided."""


class SEOverrideInvalidPath(SEInvalidOverrideException):
    """Exception raised when an invalid ``path`` is provided."""
