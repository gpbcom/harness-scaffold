from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidSettingsPartException(SEInvalidModelException):
    """Exception raised when an invalid SettingsPart is provided."""


class SESettingsPartInvalidData(SEInvalidSettingsPartException):
    """Exception raised when an invalid ``data`` is provided."""


class SESettingsPartInvalidPath(SEInvalidSettingsPartException):
    """Exception raised when an invalid ``path`` is provided."""
