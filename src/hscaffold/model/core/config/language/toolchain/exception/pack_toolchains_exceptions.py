from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPackToolchainsException(SEInvalidModelException):
    """Exception raised when an invalid PackToolchains is provided."""


class SEPackToolchainsInvalidPackId(SEInvalidPackToolchainsException):
    """Exception raised when an invalid ``pack_id`` is provided."""


class SEPackToolchainsInvalidToolchains(SEInvalidPackToolchainsException):
    """Exception raised when an invalid ``toolchains`` is provided."""
