from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidSettingsSpecException(SEInvalidModelException):
    """Exception raised when an invalid SettingsSpec is provided."""


class SESettingsSpecInvalidFormat(SEInvalidSettingsSpecException):
    """Exception raised when an invalid ``format`` is provided."""


class SESettingsSpecInvalidPath(SEInvalidSettingsSpecException):
    """Exception raised when an invalid ``path`` is provided."""


class SESettingsSpecInvalidServers(SEInvalidSettingsSpecException):
    """Exception raised when an invalid ``servers`` is provided."""


class SESettingsSpecInvalidToolList(SEInvalidSettingsSpecException):
    """Exception raised when an invalid ``tool-list`` is provided."""
