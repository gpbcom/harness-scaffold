from __future__ import annotations

from hscaffold.core.exception import SEError


class SESettingsFileError(SEError):
    """Base class for every error raised while reading or writing a settings file."""


class SESettingsFileUnparsable(SESettingsFileError):
    """Raised when a settings file is not JSON, or its JSON is not an object."""


class SESettingsFileUnreadable(SESettingsFileError):
    """Raised when a settings file cannot be read."""


class SESettingsFileUnwritable(SESettingsFileError):
    """Raised when a settings file or its folders cannot be written or removed."""
