from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidGitHostDescriptionException(SEInvalidModelException):
    """Exception raised when an invalid GitHostDescription is provided."""


class SEGitHostDescriptionInvalidCapabilities(SEInvalidGitHostDescriptionException):
    """Exception raised when an invalid ``capabilities`` is provided."""


class SEGitHostDescriptionInvalidId(SEInvalidGitHostDescriptionException):
    """Exception raised when an invalid ``id`` is provided."""


class SEGitHostDescriptionInvalidInterfaceVersion(SEInvalidGitHostDescriptionException):
    """Exception raised when an invalid ``interface_version`` is provided."""
