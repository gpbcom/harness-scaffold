from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidDesktopProfileException(SEInvalidModelException):
    """Exception raised when an invalid DesktopProfile is provided."""


class SEDesktopProfileCapabilityConflict(SEInvalidDesktopProfileException):
    """Exception raised when a capability is lacked twice, or both had and lacked."""


class SEDesktopProfileInvalidLacks(SEInvalidDesktopProfileException):
    """Exception raised when an invalid ``lacks`` is provided."""


class SEDesktopProfileInvalidList(SEInvalidDesktopProfileException):
    """Exception raised when an invalid list of strings is provided."""


class SEDesktopProfileInvalidText(SEInvalidDesktopProfileException):
    """Exception raised when an invalid text is provided."""


class SEDesktopProfileMissingParent(SEInvalidDesktopProfileException):
    """Exception raised when a field is set without the one it belongs to."""
