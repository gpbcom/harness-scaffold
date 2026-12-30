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


class SESettingsFileUnsupported(SESettingsFileError):
    """Raised when a key-managed path ends in neither ``.json`` nor ``.toml``."""


class SESettingsSpecUnreadable(SESettingsFileError):
    """Raised when the ``key-managed-files`` section of ``app.yaml`` cannot be read or is not a list of specs."""
