from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPackDescriptionException(SEInvalidModelException):
    """Exception raised when an invalid PackDescription is provided."""


class SEPackDescriptionInvalidCommentStyles(SEInvalidPackDescriptionException):
    """Exception raised when invalid ``comment_styles`` are provided."""


class SEPackDescriptionInvalidExtensions(SEInvalidPackDescriptionException):
    """Exception raised when invalid ``extensions`` are provided."""


class SEPackDescriptionInvalidId(SEInvalidPackDescriptionException):
    """Exception raised when an invalid ``id`` is provided."""


class SEPackDescriptionInvalidInterfaceVersion(SEInvalidPackDescriptionException):
    """Exception raised when an invalid ``interface_version`` is provided."""


class SEPackDescriptionInvalidName(SEInvalidPackDescriptionException):
    """Exception raised when an invalid ``name`` is provided."""


class SEPackDescriptionInvalidToolchains(SEInvalidPackDescriptionException):
    """Exception raised when invalid ``toolchains`` are provided."""
